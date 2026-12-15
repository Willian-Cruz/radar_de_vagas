"""Fixtures dos testes de integração (banco PostgreSQL de teste).

Os testes usam exclusivamente o banco ``radar_vagas_test`` (APP_ENV=test,
forçado em ``tests/conftest.py``). O schema é levado à revisão mais recente
uma vez por sessão do Pytest, e cada teste roda dentro de uma transação que
sofre rollback ao final, sem deixar dados no banco.
"""

from collections.abc import Iterator

import pytest
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from alembic import command
from alembic.config import Config
from app.db.config import RAIZ_PROJETO
from app.db.session import create_db_engine

BANCO_DE_TESTE = "radar_vagas_test"


def _config_alembic() -> Config:
    config = Config(str(RAIZ_PROJETO / "alembic.ini"))
    config.set_main_option("script_location", str(RAIZ_PROJETO / "alembic"))
    return config


@pytest.fixture(scope="session")
def engine():
    """Engine do banco de teste, com o schema na revisão mais recente."""
    engine = create_db_engine()
    try:
        with engine.connect() as conexao:
            banco = conexao.execute(text("SELECT current_database()")).scalar()
    except OperationalError as erro:
        engine.dispose()
        pytest.fail(
            "Banco de teste indisponível. Verifique o PostgreSQL, o .env.test "
            f"e as instruções do README. Detalhe: {type(erro.orig).__name__}",
            pytrace=False,
        )
    if banco != BANCO_DE_TESTE:
        engine.dispose()
        pytest.fail(
            f"Os testes de integração só rodam em {BANCO_DE_TESTE}, "
            f"mas a conexão aponta para {banco}.",
            pytrace=False,
        )
    command.upgrade(_config_alembic(), "head")
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine) -> Iterator[Session]:
    """Sessão ligada a uma transação externa que sempre sofre rollback."""
    conexao = engine.connect()
    transacao = conexao.begin()
    sessao = Session(
        bind=conexao,
        join_transaction_mode="create_savepoint",
        autoflush=False,
    )
    try:
        yield sessao
    finally:
        sessao.close()
        transacao.rollback()
        conexao.close()
