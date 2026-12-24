"""Teste do runner mínimo que não acessa banco."""

from app import executar
from app.db.config import ConfiguracaoInvalida


def test_main_recusa_configuracao_invalida_e_retorna_um(monkeypatch, capsys):
    def engine_invalido():
        raise ConfiguracaoInvalida("APP_ENV ausente")

    # Substituído de propósito: sem isto, a configuração carregaria o .env local
    # e o teste executaria o pipeline no banco de DEV.
    monkeypatch.setattr(executar, "create_db_engine", engine_invalido)

    codigo = executar.main()

    assert codigo == 1
    assert "configuracao_invalida: APP_ENV ausente" in capsys.readouterr().err
