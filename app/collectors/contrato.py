"""Contrato comum dos coletores (docs/specs/contrato-coletor.md).

O coletor entrega registros brutos (dicionários) e não os valida. A validação
fica em ``validar_registros``, uma função sem banco que o pipeline (Etapa 4)
reutiliza.
"""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Any, Literal, Protocol

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_validator,
)

VERSAO_CONTRATO = 1

TipoFonte = Literal["portal", "api"]

_DATA_ISO = re.compile(r"\d{4}-\d{2}-\d{2}")


def texto_ausente(valor: object) -> bool:
    """Indica ausência: ``None``, texto vazio ou texto só com espaços."""
    return valor is None or (isinstance(valor, str) and not valor.strip())


def identificador_do_link(link: object) -> str | None:
    """Deriva o identificador da vaga do link, removendo só os espaços nas pontas."""
    if not isinstance(link, str) or texto_ausente(link):
        return None
    return link.strip()


class OportunidadeColetada(BaseModel):
    """Registro bruto de uma vaga, sem normalização.

    Campo não informado pela fonte fica ``None``. Textos preenchidos são
    preservados como recebidos.
    """

    # hide_input_in_errors: o conteúdo do registro não aparece em mensagens de erro.
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    fonte_id_externa: str = Field(min_length=1)
    payload_original: dict[str, JsonValue] = Field(min_length=1)
    empresa_nome: str | None = None
    cargo: str | None = None
    localizacao: str | None = None
    modalidade: str | None = None
    senioridade: str | None = None
    salario: str | None = None
    beneficios: list[str] | None = None
    hard_skills: list[str] | None = None
    soft_skills: list[str] | None = None
    escolaridade: str | None = None
    experiencia: str | None = None
    certificacoes: list[str] | None = None
    idiomas: list[str] | None = None
    data_publicacao: date | None = None
    link_oportunidade: str | None = None

    @field_validator("*", mode="before")
    @classmethod
    def _texto_vazio_vira_nulo(cls, valor: Any) -> Any:
        return None if texto_ausente(valor) else valor

    @field_validator("data_publicacao", mode="before")
    @classmethod
    def _data_sem_conversao_implicita(cls, valor: Any) -> Any:
        # Sem esta checagem, números seriam lidos como timestamps.
        if texto_ausente(valor):
            return None
        if isinstance(valor, date):
            return valor
        if isinstance(valor, str) and _DATA_ISO.fullmatch(valor):
            return valor
        raise ValueError("data_publicacao deve seguir o formato AAAA-MM-DD")


class MotivoRejeicao(StrEnum):
    """Conjunto fechado dos motivos de rejeição de um registro."""

    REGISTRO_INVALIDO = "registro_invalido"
    IDENTIFICADOR_AUSENTE = "identificador_ausente"
    PAYLOAD_VAZIO = "payload_vazio"
    CAMPO_INVALIDO = "campo_invalido"
    DUPLICADO_NA_EXECUCAO = "duplicado_na_execucao"


@dataclass(frozen=True)
class Rejeicao:
    """Rejeição descrita só por posição e motivo, sem conteúdo do registro."""

    posicao: int  # posição do registro na entrega do coletor, a partir de 0
    motivo: MotivoRejeicao


@dataclass(frozen=True)
class ResultadoColeta:
    """Resultado da validação dos registros de uma execução."""

    total_recebidos: int
    validos: list[OportunidadeColetada]
    rejeitados: list[Rejeicao]


class CategoriaErroColeta(StrEnum):
    """Categorias de falha da coleta."""

    FONTE_INDISPONIVEL = "fonte_indisponivel"
    RESPOSTA_INVALIDA = "resposta_invalida"
    LIMITE_EXCEDIDO = "limite_excedido"
    AUTENTICACAO = "autenticacao"
    FIXTURE_INVALIDA = "fixture_invalida"


class ErroColeta(Exception):
    """O coletor não conseguiu coletar; a coleta é interrompida."""

    def __init__(self, categoria: CategoriaErroColeta, mensagem: str) -> None:
        super().__init__(f"{categoria}: {mensagem}")
        self.categoria = categoria


class Coletor(Protocol):
    """Interface que todo coletor cumpre. Os atributos são somente leitura."""

    @property
    def nome_fonte(self) -> str: ...

    @property
    def tipo_fonte(self) -> TipoFonte: ...

    @property
    def sintetica(self) -> bool: ...

    @property
    def versao_contrato(self) -> int: ...

    def coletar(self, parametros: Mapping[str, Any]) -> Iterable[object]:
        """Entrega os registros brutos da fonte.

        ``parametros`` nunca contém credenciais. Falhas levantam ``ErroColeta``.
        """
        ...


def _validar(registro: object) -> OportunidadeColetada | MotivoRejeicao:
    if not isinstance(registro, dict):
        return MotivoRejeicao.REGISTRO_INVALIDO
    if not registro.get("payload_original"):
        return MotivoRejeicao.PAYLOAD_VAZIO
    if texto_ausente(registro.get("fonte_id_externa")):
        return MotivoRejeicao.IDENTIFICADOR_AUSENTE
    try:
        return OportunidadeColetada.model_validate(registro)
    except ValidationError:
        return MotivoRejeicao.CAMPO_INVALIDO


def validar_registros(registros: Iterable[object]) -> ResultadoColeta:
    """Valida os registros de uma execução, na ordem de entrega.

    Cada rejeitado recebe um único motivo. Só um registro aceito ocupa o
    identificador: repetições dele são rejeitadas como duplicadas. Um
    ``ErroColeta`` levantado durante a iteração não é capturado.
    """
    validos: list[OportunidadeColetada] = []
    rejeitados: list[Rejeicao] = []
    identificadores: set[str] = set()
    total = 0

    for posicao, registro in enumerate(registros):
        total += 1
        resultado = _validar(registro)
        if isinstance(resultado, OportunidadeColetada):
            if resultado.fonte_id_externa not in identificadores:
                identificadores.add(resultado.fonte_id_externa)
                validos.append(resultado)
                continue
            resultado = MotivoRejeicao.DUPLICADO_NA_EXECUCAO
        rejeitados.append(Rejeicao(posicao, resultado))

    return ResultadoColeta(total, validos, rejeitados)
