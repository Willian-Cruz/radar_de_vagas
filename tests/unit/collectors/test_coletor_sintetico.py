"""Coletor sintético: os casos da seção 7 da especificação, sem banco de dados."""

import json
import re
from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from app.collectors.contrato import (
    CategoriaErroColeta,
    ErroColeta,
    MotivoRejeicao,
    OportunidadeColetada,
    Rejeicao,
    validar_registros,
)
from app.collectors.sintetico import FIXTURE_PADRAO, ColetorSintetico

# Posição de cada caso na fixture.
COMPLETO = 0
MINIMO = 1
TEXTOS_VAZIOS = 2
LISTAS_VAZIAS = 3
SEM_ID_COM_LINK = 4
SEM_ID_SEM_LINK = 5
PAYLOAD_VAZIO = 6
TIPO_INCORRETO = 7
DUPLICADO = 8
NAO_OBJETO = 9
ACENTOS = 10

CAMPOS_OPCIONAIS = [
    campo
    for campo, info in OportunidadeColetada.model_fields.items()
    if not info.is_required()
]


@pytest.fixture(scope="module")
def itens() -> list:
    """Itens como estão no arquivo da fixture."""
    return json.loads(FIXTURE_PADRAO.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def registros() -> list:
    """Registros brutos entregues pelo coletor."""
    return ColetorSintetico().coletar({})


def _valido(registros: list, posicao: int) -> OportunidadeColetada:
    resultado = validar_registros([registros[posicao]])
    assert resultado.rejeitados == []
    return resultado.validos[0]


def _motivo(registros: list, posicao: int) -> MotivoRejeicao:
    resultado = validar_registros([registros[posicao]])
    assert resultado.validos == []
    return resultado.rejeitados[0].motivo


def test_identificacao_do_coletor():
    coletor = ColetorSintetico()

    assert coletor.nome_fonte == "sintetico-fixture-v1"
    assert coletor.tipo_fonte == "api"
    assert coletor.sintetica is True
    assert coletor.versao_contrato == 1


def test_identificacao_do_coletor_e_imutavel():
    with pytest.raises(FrozenInstanceError):
        ColetorSintetico().sintetica = False


def test_registro_completo(registros, itens):
    oportunidade = _valido(registros, COMPLETO)

    esperado = {campo: itens[COMPLETO][campo] for campo in CAMPOS_OPCIONAIS}
    esperado["data_publicacao"] = date(2026, 12, 1)
    assert oportunidade.model_dump(include=set(CAMPOS_OPCIONAIS)) == esperado
    assert oportunidade.fonte_id_externa == "sint-001"
    assert oportunidade.payload_original == itens[COMPLETO]


def test_registro_minimo_deixa_demais_campos_nulos(registros, itens):
    oportunidade = _valido(registros, MINIMO)

    assert all(getattr(oportunidade, campo) is None for campo in CAMPOS_OPCIONAIS)
    assert oportunidade.payload_original == itens[MINIMO]


def test_textos_vazios_viram_nulos_e_payload_fica_intacto(registros, itens):
    oportunidade = _valido(registros, TEXTOS_VAZIOS)

    assert all(getattr(oportunidade, campo) is None for campo in CAMPOS_OPCIONAIS)
    assert oportunidade.payload_original == itens[TEXTOS_VAZIOS]


def test_listas_vazias_sao_preservadas(registros):
    oportunidade = _valido(registros, LISTAS_VAZIAS)

    assert oportunidade.beneficios == []
    assert oportunidade.hard_skills == []
    assert oportunidade.soft_skills == []
    assert oportunidade.certificacoes == []
    assert oportunidade.idiomas == []


def test_identificador_derivado_do_link(registros, itens):
    oportunidade = _valido(registros, SEM_ID_COM_LINK)

    link = "https://exemplo.invalid/vagas/sint-005?origem=teste"
    assert oportunidade.fonte_id_externa == link
    assert oportunidade.link_oportunidade == link
    assert "fonte_id_externa" not in oportunidade.payload_original
    assert oportunidade.payload_original == itens[SEM_ID_COM_LINK]


def test_sem_identificador_e_sem_link(registros):
    assert (
        _motivo(registros, SEM_ID_SEM_LINK) is MotivoRejeicao.IDENTIFICADOR_AUSENTE
    )


def test_payload_vazio(registros):
    assert _motivo(registros, PAYLOAD_VAZIO) is MotivoRejeicao.PAYLOAD_VAZIO


def test_tipo_incorreto_em_campo(registros):
    assert _motivo(registros, TIPO_INCORRETO) is MotivoRejeicao.CAMPO_INVALIDO


def test_identificador_repetido_rejeita_o_segundo(registros):
    resultado = validar_registros([registros[COMPLETO], registros[DUPLICADO]])

    assert [v.cargo for v in resultado.validos] == ["Engenheiro de Dados"]
    assert resultado.rejeitados == [
        Rejeicao(1, MotivoRejeicao.DUPLICADO_NA_EXECUCAO)
    ]


def test_item_que_nao_e_objeto(registros):
    assert _motivo(registros, NAO_OBJETO) is MotivoRejeicao.REGISTRO_INVALIDO


@pytest.mark.parametrize(
    "conteudo",
    [b"[{", b"", b'{"fonte_id_externa": "sint-1"}', b'["\xff"]'],
    ids=["json_malformado", "arquivo_vazio", "nao_e_lista", "nao_e_utf8"],
)
def test_fixture_invalida(tmp_path, conteudo):
    caminho = tmp_path / "fixture.json"
    caminho.write_bytes(conteudo)

    with pytest.raises(ErroColeta) as erro:
        ColetorSintetico(caminho).coletar({})

    assert erro.value.categoria is CategoriaErroColeta.FIXTURE_INVALIDA


def test_fixture_ausente(tmp_path):
    with pytest.raises(ErroColeta) as erro:
        ColetorSintetico(tmp_path / "inexistente.json").coletar({})

    assert erro.value.categoria is CategoriaErroColeta.FIXTURE_INVALIDA


def test_acentos_e_caracteres_especiais_preservados(registros, itens):
    oportunidade = _valido(registros, ACENTOS)

    for campo in ("empresa_nome", "cargo", "localizacao", "salario", "beneficios"):
        assert getattr(oportunidade, campo) == itens[ACENTOS][campo]
    assert oportunidade.cargo.startswith("  Engenheiro(a) de Dados Sênior —")
    assert oportunidade.beneficios[-1] == "日本語"


def test_fixture_inteira(registros):
    resultado = validar_registros(registros)

    assert resultado.total_recebidos == 11
    assert len(resultado.validos) == 6
    assert resultado.rejeitados == [
        Rejeicao(SEM_ID_SEM_LINK, MotivoRejeicao.IDENTIFICADOR_AUSENTE),
        Rejeicao(PAYLOAD_VAZIO, MotivoRejeicao.PAYLOAD_VAZIO),
        Rejeicao(TIPO_INCORRETO, MotivoRejeicao.CAMPO_INVALIDO),
        Rejeicao(DUPLICADO, MotivoRejeicao.DUPLICADO_NA_EXECUCAO),
        Rejeicao(NAO_OBJETO, MotivoRejeicao.REGISTRO_INVALIDO),
    ]


def test_dados_da_fixture_sao_claramente_sinteticos(itens):
    # O item vazio ({}) é o caso de payload vazio e não tem o que marcar.
    objetos = [item for item in itens if isinstance(item, dict) and item]

    for item in objetos:
        assert item["_sintetico"] is True
        if "fonte_id_externa" in item:
            assert item["fonte_id_externa"].startswith("sint-")
        if item.get("empresa_nome"):
            assert re.fullmatch(r"Empresa Sintética \d+", item["empresa_nome"])
        link = item.get("link_oportunidade", "").strip()
        if link:
            assert link.startswith("https://exemplo.invalid/")
