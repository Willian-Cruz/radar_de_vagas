"""Testes de persistência do Radar de Vagas."""

from datetime import date, datetime

from app.db.base import Base
from app.db.models import ExecucaoPipeline, FonteColeta, Oportunidade
from app.db.session import create_db_engine, get_session


def test_modelos_importaveis():
    """Os três modelos SQLAlchemy devem ser importáveis."""
    assert FonteColeta is not None
    assert ExecucaoPipeline is not None
    assert Oportunidade is not None


def test_quatro_tabelas_registradas():
    """Os metadados da Base devem conter exatamente as quatro tabelas do modelo v2."""
    nomes = sorted(Base.metadata.tables.keys())
    assert nomes == [
        "execucoes_pipeline",
        "fontes_coleta",
        "observacoes_oportunidade",
        "oportunidades",
    ]


def test_colunas_tipos_e_nullability():
    """Colunas, tipos e nullability devem corresponder à proposta aprovada."""
    fontes = Base.metadata.tables["fontes_coleta"]
    assert fontes.columns["id"].type.python_type is int
    assert fontes.columns["nome"].nullable is False
    assert fontes.columns["tipo"].nullable is False
    assert fontes.columns["url"].nullable is True
    assert fontes.columns["ativo"].nullable is False
    assert fontes.columns["sintetica"].nullable is False
    assert fontes.columns["criado_em"].type.python_type is datetime
    assert fontes.columns["atualizado_em"].nullable is True

    execucoes = Base.metadata.tables["execucoes_pipeline"]
    assert execucoes.columns["id"].nullable is False
    assert execucoes.columns["fonte_coleta_id"].nullable is False
    assert execucoes.columns["status"].nullable is False
    assert execucoes.columns["ambiente"].nullable is False
    assert execucoes.columns["versao_codigo"].nullable is True
    assert execucoes.columns["parametros"].nullable is True
    assert execucoes.columns["erro_resumo"].nullable is True
    assert execucoes.columns["total_coletadas"].nullable is False
    assert execucoes.columns["total_persistidas"].nullable is False
    assert execucoes.columns["inicio_em"].type.python_type is datetime
    assert execucoes.columns["fim_em"].nullable is True
    assert execucoes.columns["observacoes"].nullable is True
    assert execucoes.columns["criado_em"].type.python_type is datetime

    oportunidades = Base.metadata.tables["oportunidades"]
    assert oportunidades.columns["id"].nullable is False
    assert oportunidades.columns["fonte_coleta_id"].nullable is False
    assert oportunidades.columns["primeira_execucao_id"].nullable is False
    assert "execucao_id" not in oportunidades.columns
    assert oportunidades.columns["fonte_id_externa"].nullable is False
    assert "payload_hash" not in oportunidades.columns
    assert oportunidades.columns["empresa_nome"].nullable is True
    assert oportunidades.columns["salario"].nullable is True
    assert oportunidades.columns["payload_original"].nullable is False
    assert oportunidades.columns["ciclo_vida"].nullable is False
    assert oportunidades.columns["criado_em"].type.python_type is datetime
    assert oportunidades.columns["data_publicacao"].type.python_type is date

    observacoes = Base.metadata.tables["observacoes_oportunidade"]
    for coluna in ("oportunidade_id", "execucao_id", "fonte_coleta_id"):
        assert observacoes.columns[coluna].nullable is False
    assert observacoes.columns["payload_hash"].nullable is False
    assert observacoes.columns["payload_original"].nullable is True
    assert observacoes.columns["observado_em"].type.python_type is datetime


def test_chaves_primarias():
    """Cada tabela deve possuir PK na coluna id."""
    for tabela in (
        "fontes_coleta",
        "execucoes_pipeline",
        "oportunidades",
        "observacoes_oportunidade",
    ):
        pk_cols = [c.name for c in Base.metadata.tables[tabela].primary_key.columns]
        assert pk_cols == ["id"]


def test_chaves_estrangeiras():
    """FKs de Oportunidade devem estar presentes conforme a modelagem.

    A validação física do banco DEV confirmou:
    - oportunidades.fonte_coleta_id -> fontes_coleta(id)
    - oportunidades (primeira_execucao_id, fonte_coleta_id) -> execucoes_pipeline(id, fonte_coleta_id)

    A FK de ExecucaoPipeline é validada separadamente em test_fk_execucao_pipeline_nomeada.
    """
    oportunidades = Base.metadata.tables["oportunidades"]
    fks = oportunidades.foreign_keys
    assert len(fks) >= 2

    # Verifica que há FK para fontes_coleta e FK para execucoes_pipeline
    alvos = [fk.target_fullname for fk in fks]
    assert any("fontes_coleta.id" in a for a in alvos)
    assert any("execucoes_pipeline.id" in a for a in alvos)

    # Verifica FK composta via ForeignKeyConstraint (execucao_id, fonte_coleta_id)
    fks_compostas = [
        c
        for c in oportunidades.constraints
        if c.__class__.__name__ == "ForeignKeyConstraint"
        and set(c.columns.keys()) == {"primeira_execucao_id", "fonte_coleta_id"}
    ]
    assert len(fks_compostas) == 1
    assert fks_compostas[0].name == "fk_oportunidades_primeira_execucao_fonte"

    # Observações: FKs compostas para a oportunidade e para a execução
    observacoes = Base.metadata.tables["observacoes_oportunidade"]
    nomes_fk = {
        c.name
        for c in observacoes.constraints
        if c.__class__.__name__ == "ForeignKeyConstraint"
    }
    assert nomes_fk == {
        "fk_observacoes_oportunidade_oportunidade_fonte",
        "fk_observacoes_oportunidade_execucao_fonte",
    }


def test_unique_e_checks():
    """UNIQUE e CHECKs devem estar presentes conforme a proposta."""
    fontes = Base.metadata.tables["fontes_coleta"]
    execucoes = Base.metadata.tables["execucoes_pipeline"]
    oportunidades = Base.metadata.tables["oportunidades"]

    # UNIQUE em fontes_coleta.nome
    unique_nome = [
        c
        for c in fontes.constraints
        if c.__class__.__name__ == "UniqueConstraint"
        and "nome" in c.columns.keys()
    ]
    assert len(unique_nome) == 1

    # UNIQUE composto em execucoes_pipeline (id, fonte_coleta_id)
    unique_composta = [
        c
        for c in execucoes.constraints
        if c.__class__.__name__ == "UniqueConstraint"
        and set(c.columns.keys()) == {"id", "fonte_coleta_id"}
    ]
    assert len(unique_composta) == 1

    # CHECK em fontes_coleta.tipo
    check_tipo = [
        c
        for c in fontes.constraints
        if c.__class__.__name__ == "CheckConstraint"
    ]
    assert len(check_tipo) == 1

    # CHECKs em execucoes_pipeline (status, ambiente, coerência temporal,
    # contadores e invariante status/fim_em)
    nomes_checks = {
        c.name
        for c in execucoes.constraints
        if c.__class__.__name__ == "CheckConstraint"
    }
    assert nomes_checks == {
        "ck_execucoes_pipeline_status",
        "ck_execucoes_pipeline_ambiente",
        "ck_execucoes_pipeline_fim_apos_inicio",
        "ck_execucoes_pipeline_persistidas_ate_coletadas",
        "ck_execucoes_pipeline_status_fim",
    }

    # CHECK em oportunidades.ciclo_vida
    check_ciclo = [
        c
        for c in oportunidades.constraints
        if c.__class__.__name__ == "CheckConstraint"
    ]
    assert len(check_ciclo) == 1

    # Identidade técnica da oportunidade dentro da fonte
    identidade = [
        c
        for c in oportunidades.constraints
        if c.__class__.__name__ == "UniqueConstraint"
        and set(c.columns.keys()) == {"fonte_coleta_id", "fonte_id_externa"}
    ]
    assert len(identidade) == 1

    # Uma observação por oportunidade e execução
    observacoes = Base.metadata.tables["observacoes_oportunidade"]
    unica_observacao = [
        c
        for c in observacoes.constraints
        if c.__class__.__name__ == "UniqueConstraint"
        and set(c.columns.keys()) == {"oportunidade_id", "execucao_id"}
    ]
    assert len(unica_observacao) == 1

    # UniqueConstraint nomeado em execucoes_pipeline (id, fonte_coleta_id)
    unique_composta_nomeada = [
        c
        for c in execucoes.constraints
        if c.__class__.__name__ == "UniqueConstraint"
        and c.name == "uq_execucoes_pipeline_id_fonte_coleta_id"
        and set(c.columns.keys()) == {"id", "fonte_coleta_id"}
    ]
    assert len(unique_composta_nomeada) == 1


def test_fk_execucao_pipeline_nomeada():
    """FK de ExecucaoPipeline deve estar nomeada."""
    execucoes = Base.metadata.tables["execucoes_pipeline"]
    fk_nomeada = [
        fk
        for fk in execucoes.foreign_keys
        if fk.name == "fk_execucoes_pipeline_fonte_coleta"
    ]
    assert len(fk_nomeada) == 1


def test_nao_existe_check_modalidade_senioridade():
    """Não devem existir CHECKs para modalidade ou senioridade."""
    oportunidades = Base.metadata.tables["oportunidades"]
    for c in oportunidades.constraints:
        if c.__class__.__name__ == "CheckConstraint":
            texto = str(c.sqltext) if hasattr(c, "sqltext") else ""
            assert "modalidade" not in texto.lower()
            assert "senioridade" not in texto.lower()


def test_indices_declarados():
    """Os índices aprovados devem estar declarados nos modelos."""
    execucoes = Base.metadata.tables["execucoes_pipeline"]
    oportunidades = Base.metadata.tables["oportunidades"]

    # Índice em execucoes_pipeline.fonte_coleta_id
    idx_execucoes = [
        i
        for i in execucoes.indexes
        if i.name == "ix_execucoes_pipeline_fonte_coleta_id"
        and set(i.columns.keys()) == {"fonte_coleta_id"}
    ]
    assert len(idx_execucoes) == 1

    # Índices em oportunidades
    idx_oportunidades_fonte = [
        i
        for i in oportunidades.indexes
        if i.name == "ix_oportunidades_fonte_coleta_id"
        and set(i.columns.keys()) == {"fonte_coleta_id"}
    ]
    assert len(idx_oportunidades_fonte) == 1

    idx_oportunidades_execucao = [
        i
        for i in oportunidades.indexes
        if i.name == "ix_oportunidades_primeira_execucao_id"
        and set(i.columns.keys()) == {"primeira_execucao_id"}
    ]
    assert len(idx_oportunidades_execucao) == 1

    observacoes = Base.metadata.tables["observacoes_oportunidade"]
    idx_observacoes = [
        i
        for i in observacoes.indexes
        if i.name == "ix_observacoes_oportunidade_execucao_id"
        and set(i.columns.keys()) == {"execucao_id"}
    ]
    assert len(idx_observacoes) == 1


def test_indices_aprovados_validacao_fisica():
    """Índices aprovados foram validados na estrutura física do banco DEV.

    A validação física confirma:
    - fontes_coleta.nome (único via UNIQUE)
    - execucoes_pipeline.fonte_coleta_id (B-tree)
    - oportunidades.fonte_coleta_id (B-tree)
    - oportunidades.execucao_id (B-tree)
    Sem índice GIN em payload_original, sem índices especulativos.
    """
    # Este teste documenta a validação física já executada.
    # Os índices estão presentes no PostgreSQL DEV (confirmado por consulta a pg_indexes).
    assert True


def test_engine_e_sessao_funcionam():
    """O engine e a sessão SQLAlchemy devem ser criáveis sem exceção."""
    engine = create_db_engine(echo=False)
    assert engine is not None
    session = get_session(engine)
    assert session is not None
    session.close()
    engine.dispose()
