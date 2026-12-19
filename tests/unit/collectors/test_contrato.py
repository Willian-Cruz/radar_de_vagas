"""Testes do contrato dos coletores, sem banco de dados."""

from datetime import date

import pytest

from app.collectors.contrato import (
    CategoriaErroColeta,
    ErroColeta,
    MotivoRejeicao,
    OportunidadeColetada,
    Rejeicao,
    identificador_do_link,
    validar_registros,
)
from app.db.models import Oportunidade


def _registro(**campos) -> dict:
    """Registro sintético mínimo, com os campos informados por cima."""
    return {
        "fonte_id_externa": "sint-1",
        "payload_original": {"_sintetico": True},
        **campos,
    }


def test_campos_do_contrato_existem_na_tabela_de_oportunidades():
    colunas = set(Oportunidade.__table__.columns.keys())

    assert set(OportunidadeColetada.model_fields) <= colunas


def test_identificador_do_link_so_remove_espacos_nas_pontas():
    link = "  https://Exemplo.invalid/Vaga?utm=1 "

    assert identificador_do_link(link) == "https://Exemplo.invalid/Vaga?utm=1"


@pytest.mark.parametrize("link", [None, "", "   ", 10])
def test_identificador_do_link_sem_link_utilizavel(link):
    assert identificador_do_link(link) is None


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("cargo", 10),
        ("beneficios", "Vale"),
        ("hard_skills", ["Python", 1]),
        ("idiomas", {"a": "b"}),
        ("data_publicacao", "01/12/2026"),
        ("data_publicacao", "2026-13-01"),
        ("data_publicacao", 0),
        ("data_publicacao", "1764547200"),
        ("fonte_id_externa", 123),
        ("payload_original", "texto"),
        ("payload_original", {"quando": date(2026, 12, 1)}),
        ("campo_fora_do_contrato", "x"),
    ],
)
def test_valor_fora_do_contrato_e_rejeitado_como_campo_invalido(campo, valor):
    resultado = validar_registros([_registro(**{campo: valor})])

    assert resultado.validos == []
    assert resultado.rejeitados == [Rejeicao(0, MotivoRejeicao.CAMPO_INVALIDO)]


@pytest.mark.parametrize("item", [None, "texto", 1, ["a"]])
def test_item_que_nao_e_objeto_e_rejeitado(item):
    resultado = validar_registros([item])

    assert resultado.rejeitados == [Rejeicao(0, MotivoRejeicao.REGISTRO_INVALIDO)]


@pytest.mark.parametrize("payload", [None, {}, ""])
def test_payload_vazio_ou_nulo_e_rejeitado(payload):
    resultado = validar_registros([_registro(payload_original=payload)])

    assert resultado.rejeitados == [Rejeicao(0, MotivoRejeicao.PAYLOAD_VAZIO)]


def test_payload_ausente_e_rejeitado():
    resultado = validar_registros([{"fonte_id_externa": "sint-1"}])

    assert resultado.rejeitados == [Rejeicao(0, MotivoRejeicao.PAYLOAD_VAZIO)]


@pytest.mark.parametrize("identificador", [None, "", "   "])
def test_identificador_vazio_e_rejeitado(identificador):
    resultado = validar_registros([_registro(fonte_id_externa=identificador)])

    assert resultado.rejeitados == [
        Rejeicao(0, MotivoRejeicao.IDENTIFICADOR_AUSENTE)
    ]


def test_registro_rejeitado_nao_ocupa_o_identificador():
    resultado = validar_registros([_registro(cargo=1), _registro()])

    assert [r.fonte_id_externa for r in resultado.validos] == ["sint-1"]
    assert resultado.rejeitados == [Rejeicao(0, MotivoRejeicao.CAMPO_INVALIDO)]


def test_data_valida_e_convertida_para_date():
    resultado = validar_registros([_registro(data_publicacao="2026-12-01")])

    assert resultado.validos[0].data_publicacao == date(2026, 12, 1)


def test_coleta_vazia_nao_gera_rejeicao():
    resultado = validar_registros([])

    assert resultado.total_recebidos == 0
    assert resultado.validos == []
    assert resultado.rejeitados == []


def test_erro_de_coleta_durante_a_iteracao_nao_e_engolido():
    def registros():
        yield _registro()
        raise ErroColeta(CategoriaErroColeta.FONTE_INDISPONIVEL, "fonte fora do ar")

    with pytest.raises(ErroColeta) as erro:
        validar_registros(registros())

    assert erro.value.categoria is CategoriaErroColeta.FONTE_INDISPONIVEL
    assert str(erro.value) == "fonte_indisponivel: fonte fora do ar"
