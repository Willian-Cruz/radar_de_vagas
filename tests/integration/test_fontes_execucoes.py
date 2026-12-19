"""Testes de integração de fontes_coleta e execucoes_pipeline."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select, text

from app.db.models import ExecucaoPipeline, FonteColeta
from tests.integration.helpers import nova_execucao, nova_fonte, violacao

pytestmark = pytest.mark.integration


# --- fontes_coleta ---------------------------------------------------------


def test_fonte_inserida_e_consultada_com_valores_padrao(session):
    fonte = nova_fonte(session, nome="portal-sintetico", sintetica=False)
    session.expire_all()

    lida = session.execute(
        select(FonteColeta).where(FonteColeta.nome == "portal-sintetico")
    ).scalar_one()
    assert lida.id == fonte.id
    assert lida.url is None
    assert lida.ativo is True
    assert lida.sintetica is False
    assert lida.criado_em is not None
    assert lida.atualizado_em is None


def test_server_default_de_sintetica_e_falso(session):
    session.execute(
        text("INSERT INTO fontes_coleta (nome, tipo) VALUES ('fonte-sql', 'portal')")
    )
    sintetica = session.execute(
        text("SELECT sintetica FROM fontes_coleta WHERE nome = 'fonte-sql'")
    ).scalar()
    assert sintetica is False


def test_fonte_sintetica_e_persistida(session):
    nova_fonte(session, nome="fixture", sintetica=True)
    session.expire_all()
    lida = session.execute(
        select(FonteColeta).where(FonteColeta.nome == "fixture")
    ).scalar_one()
    assert lida.sintetica is True


def test_tipo_de_fonte_invalido_e_rejeitado(session):
    with violacao(session, constraint="ck_fontes_coleta_tipo"):
        nova_fonte(session, tipo="arquivo")


def test_nome_de_fonte_duplicado_e_rejeitado(session):
    nova_fonte(session, nome="duplicada")
    with violacao(session, constraint="uq_fontes_coleta_nome"):
        nova_fonte(session, nome="duplicada")


def test_atualizado_em_da_fonte_e_preenchido_na_atualizacao(session):
    fonte = nova_fonte(session)
    assert fonte.atualizado_em is None
    fonte.ativo = False
    session.flush()
    session.refresh(fonte)
    assert fonte.atualizado_em is not None


# --- execucoes_pipeline ----------------------------------------------------


def test_execucao_em_andamento_com_valores_padrao(session):
    fonte = nova_fonte(session)
    execucao = nova_execucao(session, fonte)
    session.expire_all()

    lida = session.get(ExecucaoPipeline, execucao.id)
    assert lida.status == "em_execucao"
    assert lida.ambiente == "test"
    assert lida.total_coletadas == 0
    assert lida.total_persistidas == 0
    assert lida.inicio_em is not None
    assert lida.fim_em is None
    assert lida.versao_codigo is None
    assert lida.parametros is None
    assert lida.erro_resumo is None
    assert lida.observacoes is None


def test_execucao_finalizada_com_rastreio(session):
    fonte = nova_fonte(session)
    execucao = nova_execucao(
        session,
        fonte,
        status="parcial",
        fim_em=datetime.now(UTC) + timedelta(seconds=1),
        total_coletadas=10,
        total_persistidas=8,
        versao_codigo="abc1234",
        parametros={"termos": ["engenharia de dados"], "limite": 10},
        erro_resumo="2 registros rejeitados pela validação",
    )
    session.expire_all()

    lida = session.get(ExecucaoPipeline, execucao.id)
    assert lida.parametros == {"termos": ["engenharia de dados"], "limite": 10}
    assert lida.total_coletadas - lida.total_persistidas == 2
    assert lida.erro_resumo.startswith("2 registros")


def test_execucao_pode_ser_finalizada_por_atualizacao(session):
    fonte = nova_fonte(session)
    execucao = nova_execucao(session, fonte)
    execucao.status = "sucesso"
    execucao.fim_em = datetime.now(UTC) + timedelta(seconds=1)
    session.flush()
    session.refresh(execucao)
    assert execucao.status == "sucesso"
    assert execucao.fim_em is not None


@pytest.mark.parametrize(
    ("campos", "constraint"),
    [
        ({"status": "pendente"}, "ck_execucoes_pipeline_status"),
        ({"ambiente": "staging"}, "ck_execucoes_pipeline_ambiente"),
        (
            {
                "status": "sucesso",
                "inicio_em": datetime(2026, 1, 2, tzinfo=UTC),
                "fim_em": datetime(2026, 1, 1, tzinfo=UTC),
            },
            "ck_execucoes_pipeline_fim_apos_inicio",
        ),
        (
            {"total_coletadas": 1, "total_persistidas": 5},
            "ck_execucoes_pipeline_persistidas_ate_coletadas",
        ),
        (
            {"status": "em_execucao", "fim_em": datetime(2030, 1, 1, tzinfo=UTC)},
            "ck_execucoes_pipeline_status_fim",
        ),
        ({"status": "sucesso", "fim_em": None}, "ck_execucoes_pipeline_status_fim"),
    ],
    ids=[
        "status-invalido",
        "ambiente-invalido",
        "fim-antes-do-inicio",
        "persistidas-maior-que-coletadas",
        "em-execucao-com-fim",
        "finalizada-sem-fim",
    ],
)
def test_execucao_invalida_e_rejeitada(session, campos, constraint):
    fonte = nova_fonte(session)
    with violacao(session, constraint=constraint):
        nova_execucao(session, fonte, **campos)


def test_execucao_exige_fonte_existente(session):
    with violacao(session, constraint="fk_execucoes_pipeline_fonte_coleta"):
        session.add(
            ExecucaoPipeline(
                fonte_coleta_id=-1, status="em_execucao", ambiente="test"
            )
        )


def test_execucao_exige_ambiente(session):
    fonte = nova_fonte(session)
    with violacao(session, coluna="ambiente"):
        session.add(ExecucaoPipeline(fonte_coleta_id=fonte.id, status="em_execucao"))


def test_fonte_com_execucao_nao_pode_ser_excluida(session):
    fonte = nova_fonte(session)
    nova_execucao(session, fonte)
    with violacao(session, constraint="fk_execucoes_pipeline_fonte_coleta"):
        session.delete(fonte)
