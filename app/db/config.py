"""Carregamento de configurações de conexão com o banco DEV."""

import os
from dotenv import load_dotenv

load_dotenv()


def get_database_url() -> str:
    """Constrói a URL de conexão PostgreSQL a partir das variáveis de ambiente.

    As credenciais nunca são impressas nos logs nem gravadas no código.
    """
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "radar_vagas_dev")
    user = os.getenv("POSTGRES_USER", "radar_vagas_dev")
    password = os.getenv("POSTGRES_PASSWORD", "")

    return f"postgresql+psycopg://{user}:{password}@{host}:{port}/{db}"
