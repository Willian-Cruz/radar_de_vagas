"""Testes ponta a ponta do pipeline no banco isolado de teste."""

import json
from collections.abc import Mapping
from typing import Any

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import sessionmaker

from app.collectors.contrato import (
    VERSAO_CONTRATO,
    CategoriaErroColeta,
    ErroColeta,
    TipoFonte,
)
from app.collectors.sintetico import FIXTURE_PADRAO, ColetorSintetico
from app.db.models import (
    ExecucaoPipeline,
    FonteColeta,
    ObservacaoOportunidade,
    Oportunidade,
)
from app.pipeline import executar_pipeline

pytestmark = pytest.mark.integration


@pytest.fixture
def factory(session):
    return sessionmaker(
        bind=session.connection(),
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )


def test_pipeline_persiste_fixture_e_rastreia_rejeicoes(session, factory):
    execucao = executar_pipeline(
        ColetorSintetico(), factory, versao_codigo="teste"
    )

    assert execucao.status == "parcial"
    assert execucao.total_coletadas == 11
    assert execucao.total_persistidas == 6
    assert execucao.parametros["versao_contrato"] == VERSAO_CONTRATO
    assert execucao.versao_codigo == "teste"
    assert execucao.fim_em is not None
    assert session.scalar(select(func.count()).select_from(Oportunidade)) == 6
    assert session.scalar(select(func.count()).select_from(ObservacaoOportunidade)) == 6
    fonte = session.scalar(select(FonteColeta).where(FonteColeta.nome == "sintetico-fixture-v1"))
    assert fonte is not None and fonte.sintetica is True


def test_pipeline_mesma_fixture_em_execucao_seguinte_nao_duplica_oportunidades(
    session, factory
):
    executar_pipeline(ColetorSintetico(), factory)
    segunda = executar_pipeline(ColetorSintetico(), factory)

    assert segunda.total_persistidas == 6
    assert session.scalar(select(func.count()).select_from(Oportunidade)) == 6
    assert session.scalar(select(func.count()).select_from(ObservacaoOportunidade)) == 12
    # Payload idêntico ao anterior: nenhuma observação repete o payload (NULL de SQL).
    assert session.scalar(
        select(func.count())
        .select_from(ObservacaoOportunidade)
        .where(ObservacaoOportunidade.payload_original.is_not(None))
    ) == 0
    assert session.scalar(
        select(func.count())
        .select_from(ObservacaoOportunidade)
        .where(func.jsonb_typeof(ObservacaoOportunidade.payload_original) == "null")
    ) == 0


def _fixture_modificada(tmp_path, alterar):
    itens = json.loads(FIXTURE_PADRAO.read_text(encoding="utf-8"))
    alterar(itens)
    caminho = tmp_path / "fixture.json"
    caminho.write_text(json.dumps(itens, ensure_ascii=False), encoding="utf-8")
    return ColetorSintetico(caminho_fixture=caminho)


def test_pipeline_grava_payload_na_observacao_quando_o_hash_muda(
    session, factory, tmp_path
):
    executar_pipeline(ColetorSintetico(), factory)
    coletor = _fixture_modificada(
        tmp_path, lambda itens: itens[0].update(cargo="Cargo alterado")
    )

    executar_pipeline(coletor, factory)

    com_payload = session.scalars(
        select(ObservacaoOportunidade).where(
            ObservacaoOportunidade.payload_original.is_not(None)
        )
    ).all()
    assert len(com_payload) == 1
    assert com_payload[0].payload_original["cargo"] == "Cargo alterado"
    oportunidade = session.get(Oportunidade, com_payload[0].oportunidade_id)
    assert oportunidade.payload_original["cargo"] == "Engenheiro de Dados"


def test_pipeline_registro_com_nul_falha_sozinho_e_status_fica_parcial(
    session, factory, tmp_path
):
    coletor = _fixture_modificada(
        tmp_path, lambda itens: itens[0].update(cargo="com\u0000nul")
    )

    execucao = executar_pipeline(coletor, factory)

    assert execucao.status == "parcial"
    assert execucao.total_persistidas == 5
    assert "falhas_persistencia" in execucao.erro_resumo
    assert session.scalar(select(func.count()).select_from(Oportunidade)) == 5


def test_pipeline_recusa_coletor_sintetico_em_prod(factory, monkeypatch):
    monkeypatch.setenv("APP_ENV", "prod")
    with pytest.raises(ValueError, match="sintético"):
        executar_pipeline(ColetorSintetico(), factory)


def test_pipeline_registra_falha_de_coleta_e_repropaga(factory, session):
    class ColetorQueFalha:
        nome_fonte = "teste-falha"
        tipo_fonte: TipoFonte = "api"
        sintetica = True
        versao_contrato = VERSAO_CONTRATO

        def coletar(self, parametros: Mapping[str, Any]):
            raise ErroColeta(CategoriaErroColeta.FIXTURE_INVALIDA, "detalhe privado")

    with pytest.raises(ErroColeta):
        executar_pipeline(ColetorQueFalha(), factory)

    execucao = session.scalar(
        select(ExecucaoPipeline).join(FonteColeta).where(FonteColeta.nome == "teste-falha")
    )
    assert execucao is not None
    assert execucao.status == "falha"
    assert execucao.fim_em is not None
    assert "detalhe privado" not in execucao.erro_resumo
