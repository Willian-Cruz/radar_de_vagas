"""Testes do runner mínimo (app.executar) no banco isolado de teste."""

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import sessionmaker

from app import executar
from app.collectors.contrato import CategoriaErroColeta, ErroColeta
from app.db.models import ExecucaoPipeline, Oportunidade

pytestmark = pytest.mark.integration


@pytest.fixture
def factory(session):
    return sessionmaker(
        bind=session.connection(),
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )


def test_main_executa_fixture_imprime_status_e_retorna_zero(session, factory, capsys):
    codigo = executar.main(factory)

    assert codigo == 0
    saida = capsys.readouterr().out
    assert "status=parcial" in saida
    assert "ambiente=test" in saida
    assert "total_coletadas=11" in saida
    assert "total_persistidas=6" in saida
    assert session.scalar(select(func.count()).select_from(Oportunidade)) == 6


def test_main_recusa_prod_sem_gravar_nada(session, factory, monkeypatch, capsys):
    monkeypatch.setenv("APP_ENV", "prod")

    codigo = executar.main(factory)

    assert codigo == 1
    assert "execucao_recusada" in capsys.readouterr().err
    assert session.scalar(select(func.count()).select_from(ExecucaoPipeline)) == 0


def test_main_retorna_um_quando_a_coleta_falha(session, factory, monkeypatch, capsys):
    class ColetorQueFalha:
        nome_fonte = "teste-falha-runner"
        tipo_fonte = "api"
        sintetica = True
        versao_contrato = 1

        def coletar(self, parametros):
            raise ErroColeta(CategoriaErroColeta.FIXTURE_INVALIDA, "detalhe privado")

    monkeypatch.setattr(executar, "ColetorSintetico", ColetorQueFalha)

    codigo = executar.main(factory)

    assert codigo == 1
    erro = capsys.readouterr().err
    assert "fixture_invalida" in erro
    assert "detalhe privado" not in erro
    execucao = session.scalar(select(ExecucaoPipeline))
    assert execucao.status == "falha"
