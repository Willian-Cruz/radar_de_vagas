"""Testes da validação de ambiente e da URL de conexão (ADR-0004)."""

import os

import pytest

from app.db import config
from app.db.config import (
    ConfiguracaoInvalida,
    get_app_env,
    get_database_url,
)


def _env(**extra):
    base = {
        "APP_ENV": "test",
        "POSTGRES_DB": "radar_vagas_test",
        "POSTGRES_USER": "usuario_ficticio",
        "POSTGRES_PASSWORD": "senha_ficticia",
    }
    base.update(extra)
    return {k: v for k, v in base.items() if v is not None}


def test_app_env_ausente_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="APP_ENV não definido"):
        get_app_env({})


def test_app_env_vazio_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="APP_ENV não definido"):
        get_app_env({"APP_ENV": "  "})


def test_app_env_invalido_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="APP_ENV inválido"):
        get_app_env({"APP_ENV": "staging"})


@pytest.mark.parametrize("valor", ["dev", "test", "prod"])
def test_app_env_validos(valor):
    assert get_app_env({"APP_ENV": valor}) == valor


def test_url_de_teste_valida():
    url = get_database_url(_env())
    assert url.startswith("postgresql+psycopg://")
    assert url.endswith("/radar_vagas_test")
    assert "localhost:5432" in url


def test_url_de_dev_valida():
    url = get_database_url(_env(APP_ENV="dev", POSTGRES_DB="radar_vagas_dev"))
    assert url.endswith("/radar_vagas_dev")


def test_banco_de_dev_em_ambiente_test_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="incompatível"):
        get_database_url(_env(POSTGRES_DB="radar_vagas_dev"))


def test_banco_de_teste_em_ambiente_dev_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="incompatível"):
        get_database_url(_env(APP_ENV="dev"))


def test_banco_de_prod_em_ambiente_dev_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="incompatível"):
        get_database_url(_env(APP_ENV="dev", POSTGRES_DB="radar_vagas_prod"))


def test_prod_sem_confirmacao_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="confirmação explícita"):
        get_database_url(_env(APP_ENV="prod", POSTGRES_DB="radar_vagas_prod"))


def test_prod_com_confirmacao_errada_e_recusado():
    with pytest.raises(ConfiguracaoInvalida, match="confirmação explícita"):
        get_database_url(
            _env(
                APP_ENV="prod",
                POSTGRES_DB="radar_vagas_prod",
                APP_CONFIRMA_PROD="true",
            )
        )


def test_prod_com_confirmacao_explicita_e_aceito():
    url = get_database_url(
        _env(
            APP_ENV="prod",
            POSTGRES_DB="radar_vagas_prod",
            APP_CONFIRMA_PROD="sim",
        )
    )
    assert url.endswith("/radar_vagas_prod")


@pytest.mark.parametrize(
    "variavel", ["POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD"]
)
def test_variavel_obrigatoria_ausente_e_recusada(variavel):
    with pytest.raises(ConfiguracaoInvalida, match=variavel):
        get_database_url(_env(**{variavel: None}))


def test_porta_invalida_e_recusada():
    with pytest.raises(ConfiguracaoInvalida, match="POSTGRES_PORT"):
        get_database_url(_env(POSTGRES_PORT="abc"))


def test_senha_com_caracteres_especiais_e_codificada():
    senha = "p@ss:w/rd%1"
    url = get_database_url(_env(POSTGRES_PASSWORD=senha))
    assert senha not in url
    assert "p%40ss%3Aw%2Frd%251" in url


def test_mensagens_de_erro_nao_expoem_a_senha():
    senha = "segredo_unico_123"
    with pytest.raises(ConfiguracaoInvalida) as excinfo:
        get_database_url(_env(POSTGRES_DB="radar_vagas_dev", POSTGRES_PASSWORD=senha))
    assert senha not in str(excinfo.value)


@pytest.fixture
def raiz_isolada(tmp_path, monkeypatch):
    """Projeto e variáveis de processo vazios, para testar a carga de arquivos."""
    monkeypatch.setattr(os, "environ", {})
    monkeypatch.setattr(config, "RAIZ_PROJETO", tmp_path)
    return tmp_path


def test_arquivo_env_nao_pode_selecionar_prod(raiz_isolada):
    (raiz_isolada / ".env").write_text(
        "APP_ENV=prod\n"
        "APP_CONFIRMA_PROD=sim\n"
        "POSTGRES_DB=radar_vagas_prod\n"
        "POSTGRES_USER=usuario_ficticio\n"
        "POSTGRES_PASSWORD=senha_ficticia\n",
        encoding="utf-8",
    )
    with pytest.raises(ConfiguracaoInvalida, match="não pode definir APP_ENV=prod"):
        get_database_url()
    # Nada do arquivo recusado chega ao ambiente do processo.
    assert "APP_ENV" not in os.environ
    assert "APP_CONFIRMA_PROD" not in os.environ


def test_arquivo_env_de_dev_e_carregado(raiz_isolada):
    (raiz_isolada / ".env").write_text(
        "APP_ENV=dev\n"
        "POSTGRES_DB=radar_vagas_dev\n"
        "POSTGRES_USER=usuario_ficticio\n"
        "POSTGRES_PASSWORD=senha_ficticia\n",
        encoding="utf-8",
    )
    assert get_database_url().endswith("/radar_vagas_dev")
