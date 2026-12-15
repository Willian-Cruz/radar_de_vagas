"""Testes de integração de oportunidades e observacoes_oportunidade."""

from datetime import date

import pytest
from sqlalchemy import select, text

from app.db.models import ObservacaoOportunidade, Oportunidade
from tests.integration.helpers import (
    HASH_A,
    HASH_B,
    nova_execucao,
    nova_fonte,
    nova_observacao,
    nova_oportunidade,
    violacao,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def cenario(session):
    """Uma fonte, uma execução e uma oportunidade sintéticas."""
    fonte = nova_fonte(session)
    execucao = nova_execucao(session, fonte)
    oportunidade = nova_oportunidade(session, fonte, execucao)
    return fonte, execucao, oportunidade


# --- oportunidades ---------------------------------------------------------


def test_oportunidade_minima_mantem_campos_ausentes_como_null(session, cenario):
    _, _, oportunidade = cenario
    session.expire_all()

    lida = session.get(Oportunidade, oportunidade.id)
    for campo in (
        "empresa_nome",
        "cargo",
        "localizacao",
        "modalidade",
        "senioridade",
        "salario",
        "beneficios",
        "hard_skills",
        "soft_skills",
        "escolaridade",
        "experiencia",
        "certificacoes",
        "idiomas",
        "data_publicacao",
        "link_oportunidade",
        "atualizado_em",
    ):
        assert getattr(lida, campo) is None, campo
    assert lida.ciclo_vida == "encontrada"
    assert lida.criado_em is not None


def test_oportunidade_completa_e_consultada(session):
    fonte = nova_fonte(session)
    execucao = nova_execucao(session, fonte)
    oportunidade = nova_oportunidade(
        session,
        fonte,
        execucao,
        empresa_nome="Empresa Sintética",
        cargo="Engenheiro(a) de Dados",
        localizacao="São Paulo, SP",
        modalidade="híbrido",
        senioridade="pleno",
        salario="R$ 8.000 a R$ 10.000 (texto livre)",
        beneficios=["VR", "plano de saúde"],
        hard_skills=["Python", "SQL"],
        soft_skills=["comunicação"],
        certificacoes=[],
        idiomas=["inglês intermediário"],
        data_publicacao=date(2026, 12, 1),
        link_oportunidade="https://exemplo.invalid/vaga/1",
    )
    session.expire_all()

    lida = session.get(Oportunidade, oportunidade.id)
    assert lida.hard_skills == ["Python", "SQL"]
    assert lida.certificacoes == []
    assert lida.data_publicacao == date(2026, 12, 1)
    assert lida.salario.startswith("R$ 8.000")


def test_payload_original_jsonb_preserva_o_conteudo(session):
    fonte = nova_fonte(session)
    execucao = nova_execucao(session, fonte)
    payload = {
        "titulo": "Analista de Dados",
        "local": {"cidade": "Belo Horizonte", "uf": "MG"},
        "tags": ["sql", "bi"],
        "salario": None,
        "remoto": False,
        "acentuação": "coração",
    }
    oportunidade = nova_oportunidade(session, fonte, execucao, payload_original=payload)
    session.expire_all()
    assert session.get(Oportunidade, oportunidade.id).payload_original == payload


def test_server_default_do_ciclo_de_vida(session, cenario):
    fonte, execucao, _ = cenario
    session.execute(
        text(
            "INSERT INTO oportunidades "
            "(fonte_coleta_id, primeira_execucao_id, fonte_id_externa, "
            "payload_original) VALUES (:f, :e, 'via-sql', '{}')"
        ),
        {"f": fonte.id, "e": execucao.id},
    )
    ciclo = session.execute(
        text("SELECT ciclo_vida FROM oportunidades WHERE fonte_id_externa = 'via-sql'")
    ).scalar()
    assert ciclo == "encontrada"


def test_ciclo_de_vida_invalido_e_rejeitado(session, cenario):
    fonte, execucao, _ = cenario
    with violacao(session, constraint="ck_oportunidades_ciclo_vida"):
        nova_oportunidade(session, fonte, execucao, ciclo_vida="arquivada")


@pytest.mark.parametrize("ciclo", ["encontrada", "ativa", "possivelmente_encerrada", "encerrada"])
def test_ciclos_de_vida_validos_sao_aceitos(session, cenario, ciclo):
    fonte, execucao, _ = cenario
    oportunidade = nova_oportunidade(session, fonte, execucao, ciclo_vida=ciclo)
    assert oportunidade.ciclo_vida == ciclo


def test_fonte_id_externa_e_obrigatorio(session, cenario):
    fonte, execucao, _ = cenario
    with violacao(session, coluna="fonte_id_externa"):
        nova_oportunidade(session, fonte, execucao, fonte_id_externa=None)


def test_payload_original_e_obrigatorio(session, cenario):
    fonte, execucao, _ = cenario
    with violacao(session, coluna="payload_original"):
        session.add(
            Oportunidade(
                fonte_coleta_id=fonte.id,
                primeira_execucao_id=execucao.id,
                fonte_id_externa="sem-payload",
            )
        )


def test_identidade_duplicada_na_mesma_fonte_e_rejeitada(session, cenario):
    fonte, execucao, oportunidade = cenario
    with violacao(
        session, constraint="uq_oportunidades_fonte_coleta_id_fonte_id_externa"
    ):
        nova_oportunidade(
            session, fonte, execucao, fonte_id_externa=oportunidade.fonte_id_externa
        )


def test_mesma_identidade_em_fontes_diferentes_e_aceita(session, cenario):
    _, _, oportunidade = cenario
    outra_fonte = nova_fonte(session)
    outra_execucao = nova_execucao(session, outra_fonte)
    outra = nova_oportunidade(
        session,
        outra_fonte,
        outra_execucao,
        fonte_id_externa=oportunidade.fonte_id_externa,
    )
    assert outra.id != oportunidade.id


def test_execucao_de_outra_fonte_e_rejeitada(session, cenario):
    fonte, _, _ = cenario
    outra_fonte = nova_fonte(session)
    execucao_da_outra = nova_execucao(session, outra_fonte)
    with violacao(session, constraint="fk_oportunidades_primeira_execucao_fonte"):
        nova_oportunidade(session, fonte, execucao_da_outra)


def test_execucao_inexistente_e_rejeitada(session, cenario):
    fonte, _, _ = cenario
    with violacao(session, constraint="fk_oportunidades_primeira_execucao_fonte"):
        session.add(
            Oportunidade(
                fonte_coleta_id=fonte.id,
                primeira_execucao_id=-1,
                fonte_id_externa="execucao-inexistente",
                payload_original={},
            )
        )


def test_atualizado_em_e_preenchido_na_atualizacao(session, cenario):
    _, _, oportunidade = cenario
    assert oportunidade.atualizado_em is None
    oportunidade.cargo = "Cientista de Dados"
    session.flush()
    session.refresh(oportunidade)
    assert oportunidade.atualizado_em is not None


def test_payload_original_nao_e_alterado_por_novas_observacoes(session, cenario):
    _, execucao, oportunidade = cenario
    original = dict(oportunidade.payload_original)
    nova_observacao(session, oportunidade, execucao, payload_hash=HASH_A)
    session.expire_all()
    assert session.get(Oportunidade, oportunidade.id).payload_original == original


# --- observacoes_oportunidade ---------------------------------------------


def test_observacao_inserida_e_consultada(session, cenario):
    _, execucao, oportunidade = cenario
    observacao = nova_observacao(session, oportunidade, execucao)
    session.expire_all()

    lida = session.get(ObservacaoOportunidade, observacao.id)
    assert lida.payload_hash == HASH_A
    assert lida.payload_original is None
    assert lida.observado_em is not None


def test_mesma_oportunidade_em_execucoes_diferentes_e_aceita(session, cenario):
    fonte, execucao, oportunidade = cenario
    segunda = nova_execucao(session, fonte)
    nova_observacao(session, oportunidade, execucao)
    nova_observacao(session, oportunidade, segunda)
    total = session.execute(
        select(ObservacaoOportunidade).where(
            ObservacaoOportunidade.oportunidade_id == oportunidade.id
        )
    ).scalars()
    assert len(list(total)) == 2


def test_observacao_duplicada_na_mesma_execucao_e_rejeitada(session, cenario):
    _, execucao, oportunidade = cenario
    nova_observacao(session, oportunidade, execucao)
    with violacao(
        session,
        constraint="uq_observacoes_oportunidade_oportunidade_id_execucao_id",
    ):
        nova_observacao(session, oportunidade, execucao, payload_hash=HASH_B)


def test_observacao_com_execucao_de_outra_fonte_e_rejeitada(session, cenario):
    _, _, oportunidade = cenario
    outra_fonte = nova_fonte(session)
    execucao_da_outra = nova_execucao(session, outra_fonte)
    with violacao(session, constraint="fk_observacoes_oportunidade_execucao_fonte"):
        nova_observacao(session, oportunidade, execucao_da_outra)


def test_observacao_com_fonte_divergente_da_oportunidade_e_rejeitada(session, cenario):
    _, _, oportunidade = cenario
    outra_fonte = nova_fonte(session)
    execucao_da_outra = nova_execucao(session, outra_fonte)
    with violacao(
        session, constraint="fk_observacoes_oportunidade_oportunidade_fonte"
    ):
        nova_observacao(
            session,
            oportunidade,
            execucao_da_outra,
            fonte_coleta_id=outra_fonte.id,
        )


@pytest.mark.parametrize(
    "hash_invalido",
    ["xyz", "a" * 63, "a" * 65, "A" * 64, "g" * 64],
    ids=["curto-demais", "63-chars", "65-chars", "maiusculas", "nao-hexadecimal"],
)
def test_hash_invalido_e_rejeitado(session, cenario, hash_invalido):
    _, execucao, oportunidade = cenario
    with violacao(session, constraint="ck_observacoes_oportunidade_payload_hash"):
        nova_observacao(session, oportunidade, execucao, payload_hash=hash_invalido)


def test_oportunidade_com_observacao_nao_pode_ser_excluida(session, cenario):
    _, execucao, oportunidade = cenario
    nova_observacao(session, oportunidade, execucao)
    with violacao(session, constraint="fk_observacoes_oportunidade_oportunidade_fonte"):
        session.delete(oportunidade)


def test_execucao_com_observacao_nao_pode_ser_excluida(session, cenario):
    _, execucao, oportunidade = cenario
    nova_observacao(session, oportunidade, execucao)
    # A oportunidade também referencia a execução; ambas protegem o histórico.
    with violacao(session):
        session.delete(execucao)


def test_historico_de_payload_conforme_a_regra_documentada(session):
    """Reconstrói o payload em um instante, como descrito na proposta v2.

    Regra: payload da observação mais recente com payload não nulo e
    ``observado_em <= t``; se não houver, o payload da própria oportunidade.
    """
    fonte = nova_fonte(session)
    primeira = nova_execucao(session, fonte)
    segunda = nova_execucao(session, fonte)
    terceira = nova_execucao(session, fonte)
    oportunidade = nova_oportunidade(
        session, fonte, primeira, payload_original={"versao": 1}
    )
    nova_observacao(session, oportunidade, primeira, payload_hash=HASH_A)
    nova_observacao(
        session,
        oportunidade,
        segunda,
        payload_hash=HASH_B,
        payload_original={"versao": 2},
    )
    nova_observacao(session, oportunidade, terceira, payload_hash=HASH_B)

    consulta = text(
        """
        SELECT COALESCE(
            (SELECT o.payload_original
               FROM observacoes_oportunidade o
              WHERE o.oportunidade_id = :id
                AND o.execucao_id <= :limite
                AND o.payload_original IS NOT NULL
              ORDER BY o.execucao_id DESC
              LIMIT 1),
            (SELECT p.payload_original FROM oportunidades p WHERE p.id = :id)
        )
        """
    )

    def payload_ate(execucao):
        return session.execute(
            consulta, {"id": oportunidade.id, "limite": execucao.id}
        ).scalar()

    assert payload_ate(primeira) == {"versao": 1}
    assert payload_ate(segunda) == {"versao": 2}
    assert payload_ate(terceira) == {"versao": 2}
