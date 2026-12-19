"""Fábricas de dados sintéticos para os testes de integração."""

from contextlib import contextmanager
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import (
    ExecucaoPipeline,
    FonteColeta,
    ObservacaoOportunidade,
    Oportunidade,
)

HASH_A = "a" * 64
HASH_B = "b" * 64


def _sufixo() -> str:
    return uuid4().hex[:12]


def nova_fonte(session: Session, **campos) -> FonteColeta:
    dados = {"nome": f"fonte-{_sufixo()}", "tipo": "api", "sintetica": True}
    dados.update(campos)
    fonte = FonteColeta(**dados)
    session.add(fonte)
    session.flush()
    return fonte


def nova_execucao(
    session: Session, fonte: FonteColeta, **campos
) -> ExecucaoPipeline:
    dados = {
        "fonte_coleta_id": fonte.id,
        "status": "em_execucao",
        "ambiente": "test",
    }
    dados.update(campos)
    execucao = ExecucaoPipeline(**dados)
    session.add(execucao)
    session.flush()
    return execucao


def nova_oportunidade(
    session: Session,
    fonte: FonteColeta,
    execucao: ExecucaoPipeline,
    **campos,
) -> Oportunidade:
    dados = {
        "fonte_coleta_id": fonte.id,
        "primeira_execucao_id": execucao.id,
        "fonte_id_externa": f"vaga-{_sufixo()}",
        "payload_original": {"origem": "sintetico"},
    }
    dados.update(campos)
    oportunidade = Oportunidade(**dados)
    session.add(oportunidade)
    session.flush()
    return oportunidade


def nova_observacao(
    session: Session,
    oportunidade: Oportunidade,
    execucao: ExecucaoPipeline,
    **campos,
) -> ObservacaoOportunidade:
    dados = {
        "oportunidade_id": oportunidade.id,
        "execucao_id": execucao.id,
        "fonte_coleta_id": oportunidade.fonte_coleta_id,
        "payload_hash": HASH_A,
    }
    dados.update(campos)
    observacao = ObservacaoOportunidade(**dados)
    session.add(observacao)
    session.flush()
    return observacao


@contextmanager
def violacao(
    session: Session, *, constraint: str | None = None, coluna: str | None = None
):
    """Espera uma violação de integridade dentro de um savepoint.

    O corpo do bloco deve adicionar, alterar ou remover objetos; o flush é
    feito ao final. Opcionalmente confere a constraint ou a coluna violada.
    """
    with pytest.raises(IntegrityError) as excinfo:
        with session.begin_nested():
            yield
            session.flush()
    diag = excinfo.value.orig.diag
    if constraint is not None:
        assert diag.constraint_name == constraint
    if coluna is not None:
        assert diag.column_name == coluna
