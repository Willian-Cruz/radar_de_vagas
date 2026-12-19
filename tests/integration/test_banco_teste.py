"""Garantias do ambiente de testes de integração."""

import logging

import pytest
from sqlalchemy import text

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from app.db import models  # noqa: F401  (popula Base.metadata)
from app.db.base import Base
from app.db.config import RAIZ_PROJETO
from tests.integration.conftest import BANCO_DE_TESTE, _config_alembic

pytestmark = pytest.mark.integration


def test_conexao_aponta_para_o_banco_de_teste(session):
    assert session.execute(text("SELECT current_database()")).scalar() == (
        BANCO_DE_TESTE
    )


def test_usuario_da_aplicacao_nao_e_superusuario(session):
    superusuario = session.execute(
        text("SELECT rolsuper FROM pg_roles WHERE rolname = current_user")
    ).scalar()
    assert superusuario is False


def test_schema_na_revisao_mais_recente(session):
    config = Config(str(RAIZ_PROJETO / "alembic.ini"))
    config.set_main_option("script_location", str(RAIZ_PROJETO / "alembic"))
    head = ScriptDirectory.from_config(config).get_current_head()
    atual = session.execute(text("SELECT version_num FROM alembic_version")).scalar()
    assert atual == head


def test_modelos_sem_divergencia_do_banco(engine):
    """Compara também os valores padrão, que o ``alembic check`` não verifica."""
    with engine.connect() as conexao:
        contexto = MigrationContext.configure(
            conexao,
            opts={"compare_type": True, "compare_server_default": True},
        )
        assert compare_metadata(contexto, Base.metadata) == []


def test_alembic_nao_desativa_loggers_existentes(engine):
    logger = logging.getLogger("radar.teste_loggers")
    command.upgrade(_config_alembic(), "head")
    assert logger.disabled is False


def test_quatro_tabelas_do_modelo_existem(session):
    tabelas = set(
        session.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        ).scalars()
    )
    assert {
        "fontes_coleta",
        "execucoes_pipeline",
        "oportunidades",
        "observacoes_oportunidade",
    } <= tabelas


@pytest.mark.parametrize(
    "tabela",
    [
        "observacoes_oportunidade",
        "oportunidades",
        "execucoes_pipeline",
        "fontes_coleta",
    ],
)
def test_banco_de_teste_nao_acumula_dados(session, tabela):
    """O rollback por teste não deve deixar linhas nas tabelas.

    O banco ``radar_vagas_test`` é dedicado e permanece vazio fora das
    transações dos testes.
    """
    total = session.execute(text(f"SELECT count(*) FROM {tabela}")).scalar()
    assert total == 0
