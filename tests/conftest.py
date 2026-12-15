"""Configuração do Pytest: os testes sempre rodam no ambiente ``test``."""

import os

# Forçado (e não apenas definido por padrão) para que os testes nunca
# executem contra o ambiente dev ou prod, mesmo que APP_ENV esteja exportado.
os.environ["APP_ENV"] = "test"
