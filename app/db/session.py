"""Criação do engine SQLAlchemy e configuração de sessões."""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from .config import get_database_url


def create_db_engine(echo: bool = False):
    """Cria o engine SQLAlchemy conectado ao banco do ambiente atual.

    O ambiente (APP_ENV) e a URL de conexão são validados por
    ``get_database_url``. Senhas nunca são impressas nos logs.
    """
    database_url = get_database_url()
    return create_engine(database_url, echo=echo)


def create_session_factory(engine):
    """Retorna uma fábrica de sessões SQLAlchemy vinculada ao engine."""
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_session(engine) -> Session:
    """Cria e retorna uma nova sessão SQLAlchemy."""
    session_factory = create_session_factory(engine)
    return session_factory()
