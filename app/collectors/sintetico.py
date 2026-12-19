"""Coletor sintético: lê um arquivo JSON versionado, sem rede e sem banco.

A fixture simula a resposta de uma fonte: uma lista de itens "como recebidos".
Cada item é preservado inteiro em ``payload_original``; os campos do contrato
são copiados dele sem normalização.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar

from .contrato import (
    VERSAO_CONTRATO,
    CategoriaErroColeta,
    ErroColeta,
    OportunidadeColetada,
    TipoFonte,
    identificador_do_link,
    texto_ausente,
)

FIXTURE_PADRAO = Path(__file__).parent / "fixtures" / "sintetico_v1.json"


def _montar_registro(item: object) -> object:
    # Item que não é objeto segue como veio, para a validação rejeitá-lo.
    if not isinstance(item, dict):
        return item
    registro = {
        campo: item[campo]
        for campo in OportunidadeColetada.model_fields
        if campo in item
    }
    if texto_ausente(registro.get("fonte_id_externa")):
        derivado = identificador_do_link(registro.get("link_oportunidade"))
        if derivado is not None:
            registro["fonte_id_externa"] = derivado
    registro["payload_original"] = item
    return registro


@dataclass(frozen=True)
class ColetorSintetico:
    """Coletor de dados sintéticos."""

    nome_fonte: ClassVar[str] = "sintetico-fixture-v1"
    tipo_fonte: ClassVar[TipoFonte] = "api"
    sintetica: ClassVar[bool] = True
    versao_contrato: ClassVar[int] = VERSAO_CONTRATO

    caminho_fixture: Path = FIXTURE_PADRAO

    def coletar(self, parametros: Mapping[str, Any]) -> list[object]:
        """Entrega todos os itens da fixture; nenhum parâmetro filtra o resultado."""
        try:
            conteudo = json.loads(self.caminho_fixture.read_text(encoding="utf-8"))
        except (OSError, ValueError) as erro:
            raise ErroColeta(
                CategoriaErroColeta.FIXTURE_INVALIDA,
                f"fixture ausente ou ilegível: {self.caminho_fixture.name}",
            ) from erro
        if not isinstance(conteudo, list):
            raise ErroColeta(
                CategoriaErroColeta.FIXTURE_INVALIDA,
                "a fixture deve conter uma lista de itens",
            )
        return [_montar_registro(item) for item in conteudo]
