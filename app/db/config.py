"""Configuração de ambiente e conexão com o banco (ADR-0004).

A variável ``APP_ENV`` (``dev``, ``test`` ou ``prod``) é obrigatória e não
possui valor padrão. O nome do banco precisa corresponder ao ambiente, e o
ambiente ``prod`` exige uma confirmação explícita adicional.

Credenciais nunca são impressas, registradas em logs nem incluídas em
mensagens de erro.
"""

import os
from collections.abc import Mapping
from pathlib import Path

from dotenv import dotenv_values, load_dotenv
from sqlalchemy.engine import URL

AMBIENTES = ("dev", "test", "prod")

BANCO_POR_AMBIENTE = {
    "dev": "radar_vagas_dev",
    "test": "radar_vagas_test",
    "prod": "radar_vagas_prod",
}

# Arquivo de variáveis carregado por ambiente. PROD não usa arquivo: as
# variáveis devem vir do ambiente do servidor ou da plataforma (ADR-0003).
ARQUIVO_ENV_POR_AMBIENTE = {
    "dev": ".env",
    "test": ".env.test",
}

VARIAVEL_CONFIRMACAO_PROD = "APP_CONFIRMA_PROD"
VALOR_CONFIRMACAO_PROD = "sim"

RAIZ_PROJETO = Path(__file__).resolve().parents[2]


class ConfiguracaoInvalida(RuntimeError):
    """Configuração de ambiente ausente, inválida ou insegura."""


def carregar_env() -> None:
    """Carrega o arquivo de variáveis do ambiente atual, de forma explícita.

    Variáveis já definidas no processo têm precedência sobre o arquivo.
    Se ``APP_ENV`` não estiver definido, tenta ``.env`` (ambiente DEV), que
    deve conter ``APP_ENV``. Em ``prod`` nenhum arquivo é carregado, e um
    arquivo que tente selecionar ``prod`` é recusado.
    """
    app_env = os.environ.get("APP_ENV")
    if app_env == "prod":
        return
    nome_arquivo = ARQUIVO_ENV_POR_AMBIENTE.get(app_env or "dev")
    if nome_arquivo is None:
        return
    caminho = RAIZ_PROJETO / nome_arquivo
    if app_env is None and dotenv_values(caminho).get("APP_ENV") == "prod":
        raise ConfiguracaoInvalida(
            f"{nome_arquivo} não pode definir APP_ENV=prod: em prod as variáveis "
            "vêm do ambiente do servidor."
        )
    load_dotenv(caminho, override=False)


def get_app_env(environ: Mapping[str, str] | None = None) -> str:
    """Retorna o ambiente atual, recusando valor ausente ou inválido."""
    environ = os.environ if environ is None else environ
    valor = environ.get("APP_ENV")
    if valor is None or valor.strip() == "":
        raise ConfiguracaoInvalida(
            "APP_ENV não definido. Informe um dos valores: "
            + ", ".join(AMBIENTES)
            + "."
        )
    if valor not in AMBIENTES:
        raise ConfiguracaoInvalida(
            "APP_ENV inválido. Valores aceitos: " + ", ".join(AMBIENTES) + "."
        )
    return valor


def _obrigatoria(environ: Mapping[str, str], nome: str) -> str:
    valor = environ.get(nome)
    if valor is None or valor == "":
        raise ConfiguracaoInvalida(f"Variável obrigatória ausente: {nome}.")
    return valor


def get_database_url(environ: Mapping[str, str] | None = None) -> str:
    """Constrói a URL de conexão PostgreSQL validando o ambiente.

    Se ``environ`` não for informado, carrega o arquivo do ambiente e usa
    ``os.environ``. Recusa combinações inseguras: banco incompatível com o
    ambiente e ``prod`` sem confirmação explícita.
    """
    if environ is None:
        carregar_env()
        environ = os.environ

    app_env = get_app_env(environ)

    banco = _obrigatoria(environ, "POSTGRES_DB")
    usuario = _obrigatoria(environ, "POSTGRES_USER")
    senha = _obrigatoria(environ, "POSTGRES_PASSWORD")
    host = environ.get("POSTGRES_HOST") or "localhost"
    porta_texto = environ.get("POSTGRES_PORT") or "5432"

    banco_esperado = BANCO_POR_AMBIENTE[app_env]
    if banco != banco_esperado:
        raise ConfiguracaoInvalida(
            f"POSTGRES_DB incompatível com APP_ENV={app_env}: "
            f"o banco esperado é {banco_esperado}."
        )

    if app_env == "prod" and (
        environ.get(VARIAVEL_CONFIRMACAO_PROD) != VALOR_CONFIRMACAO_PROD
    ):
        raise ConfiguracaoInvalida(
            "Ambiente prod exige confirmação explícita "
            f"({VARIAVEL_CONFIRMACAO_PROD}={VALOR_CONFIRMACAO_PROD})."
        )

    try:
        porta = int(porta_texto)
    except ValueError:
        raise ConfiguracaoInvalida("POSTGRES_PORT deve ser um número.") from None

    url = URL.create(
        "postgresql+psycopg",
        username=usuario,
        password=senha,
        host=host,
        port=porta,
        database=banco,
    )
    return url.render_as_string(hide_password=False)
