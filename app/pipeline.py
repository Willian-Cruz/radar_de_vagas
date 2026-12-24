"""Coordenação sequencial da coleta e persistência em PostgreSQL."""

import hashlib
import json
import logging
import subprocess
from collections import Counter
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import null, select
from sqlalchemy.orm import Session, sessionmaker

from app.collectors.contrato import Coletor, ErroColeta, validar_registros
from app.db.config import get_app_env
from app.db.models import (
    ExecucaoPipeline,
    FonteColeta,
    ObservacaoOportunidade,
    Oportunidade,
)

logger = logging.getLogger(__name__)


def _versao_codigo() -> str | None:
    """Retorna o commit atual se Git estiver disponível."""
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def _hash_payload(payload: dict[str, Any]) -> str:
    serializado = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    if "\u0000" in serializado:
        raise ValueError("payload contém caractere não aceito pelo PostgreSQL JSONB")
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


def _gravar_registro(
    session: Session,
    fonte: FonteColeta,
    execucao: ExecucaoPipeline,
    registro: Any,
) -> None:
    """Grava a oportunidade e sua observação dentro do savepoint do chamador."""
    oportunidade = session.scalar(
        select(Oportunidade).where(
            Oportunidade.fonte_coleta_id == fonte.id,
            Oportunidade.fonte_id_externa == registro.fonte_id_externa,
        )
    )
    payload_hash = _hash_payload(registro.payload_original)
    if oportunidade is None:
        oportunidade = Oportunidade(
            fonte_coleta_id=fonte.id,
            primeira_execucao_id=execucao.id,
            fonte_id_externa=registro.fonte_id_externa,
            payload_original=registro.payload_original,
            **registro.model_dump(
                exclude={"fonte_id_externa", "payload_original"}
            ),
        )
        session.add(oportunidade)
        session.flush()
        payload_observacao = None
    else:
        anterior = session.scalar(
            select(ObservacaoOportunidade.payload_hash)
            .where(ObservacaoOportunidade.oportunidade_id == oportunidade.id)
            .order_by(
                ObservacaoOportunidade.observado_em.desc(),
                ObservacaoOportunidade.id.desc(),
            )
            .limit(1)
        )
        payload_observacao = (
            registro.payload_original if anterior != payload_hash else None
        )
    session.add(
        ObservacaoOportunidade(
            oportunidade_id=oportunidade.id,
            execucao_id=execucao.id,
            fonte_coleta_id=fonte.id,
            payload_hash=payload_hash,
            # null() grava NULL de SQL; um None puro viraria o JSON "null" em JSONB.
            payload_original=null() if payload_observacao is None else payload_observacao,
        )
    )
    session.flush()


def executar_pipeline(
    coletor: Coletor,
    session_factory: sessionmaker[Session],
    parametros: dict[str, Any] | None = None,
    *,
    versao_codigo: str | None = None,
) -> ExecucaoPipeline:
    """Executa um coletor sequencial, registrando execução e resultados.

    A sessão deve apontar para um banco cujo schema já foi migrado. O pipeline
    não executa DDL nem migrations.
    """
    ambiente = get_app_env()
    if coletor.sintetica and ambiente == "prod":
        raise ValueError("coletor sintético não pode executar em PROD")
    parametros_execucao = dict(parametros or {})
    if any("cred" in chave.lower() or "token" in chave.lower() for chave in parametros_execucao):
        raise ValueError("parâmetros não podem conter credenciais")
    parametros_execucao["versao_contrato"] = coletor.versao_contrato
    codigo = versao_codigo if versao_codigo is not None else _versao_codigo()
    inicio = datetime.now(UTC)

    with session_factory() as session:
        fonte = session.scalar(select(FonteColeta).where(FonteColeta.nome == coletor.nome_fonte))
        if fonte is None:
            fonte = FonteColeta(
                nome=coletor.nome_fonte,
                tipo=coletor.tipo_fonte,
                sintetica=coletor.sintetica,
            )
            session.add(fonte)
            session.commit()
        elif fonte.sintetica != coletor.sintetica or fonte.tipo != coletor.tipo_fonte:
            raise ValueError("identificação do coletor diverge da fonte cadastrada")
        if not fonte.ativo:
            raise ValueError("fonte inativa")

        execucao = ExecucaoPipeline(
            fonte_coleta_id=fonte.id,
            status="em_execucao",
            ambiente=ambiente,
            inicio_em=inicio,
            versao_codigo=codigo,
            parametros=parametros_execucao,
        )
        session.add(execucao)
        session.commit()
        session.refresh(execucao)
        execucao_id = execucao.id
        fonte_id = fonte.id
        logger.info(
            "evento=execucao_iniciada execucao_id=%s fonte=%s",
            execucao_id,
            coletor.nome_fonte,
        )

        total_recebidos = total_persistidas = 0
        rejeicoes: Counter[str] = Counter()
        erros_registro = 0
        status = "sucesso"
        erro_resumo = None
        erro_a_repropagar: Exception | None = None
        try:
            resultado = validar_registros(coletor.coletar(parametros_execucao))
            total_recebidos = resultado.total_recebidos
            for rejeicao in resultado.rejeitados:
                rejeicoes[rejeicao.motivo.value] += 1
                logger.warning(
                    "evento=registro_rejeitado execucao_id=%s posicao=%s motivo=%s",
                    execucao_id,
                    rejeicao.posicao,
                    rejeicao.motivo.value,
                )
            for registro in resultado.validos:
                try:
                    with session.begin_nested():
                        fonte = session.get(FonteColeta, fonte_id)
                        execucao = session.get(ExecucaoPipeline, execucao_id)
                        _gravar_registro(session, fonte, execucao, registro)
                    total_persistidas += 1
                except Exception as erro:
                    erros_registro += 1
                    logger.error(
                        "evento=registro_falhou execucao_id=%s categoria=%s",
                        execucao_id,
                        type(erro).__name__,
                    )
            if total_recebidos and total_persistidas == 0:
                status = "falha"
            elif rejeicoes or erros_registro:
                status = "parcial" if total_persistidas else "falha"
            if rejeicoes or erros_registro:
                erro_resumo = json.dumps(
                    {"rejeicoes": dict(rejeicoes), "falhas_persistencia": erros_registro},
                    sort_keys=True,
                )
        except ErroColeta as erro:
            status = "falha"
            erro_resumo = f"{erro.categoria.value}: coleta interrompida"
            erro_a_repropagar = erro
            logger.error(
                "evento=coleta_falhou execucao_id=%s categoria=%s",
                execucao_id,
                erro.categoria.value,
            )
        except Exception as erro:
            status = "falha"
            erro_resumo = f"erro_inesperado: {type(erro).__name__}"
            logger.exception("evento=coleta_falhou execucao_id=%s", execucao_id)
            erro_a_repropagar = erro

        execucao = session.get(ExecucaoPipeline, execucao_id)
        execucao.total_coletadas = total_recebidos
        execucao.total_persistidas = total_persistidas
        execucao.status = status
        execucao.fim_em = datetime.now(UTC)
        execucao.erro_resumo = erro_resumo
        session.commit()
        logger.info(
            "evento=execucao_finalizada execucao_id=%s fonte=%s status=%s "
            "total_coletadas=%s total_persistidas=%s rejeitados=%s duracao_s=%.3f",
            execucao_id,
            coletor.nome_fonte,
            status,
            total_recebidos,
            total_persistidas,
            sum(rejeicoes.values()),
            (execucao.fim_em - inicio).total_seconds(),
        )
        session.expunge(execucao)
        if erro_a_repropagar is not None:
            raise erro_a_repropagar
        return execucao
