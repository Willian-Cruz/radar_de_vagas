"""criar tabelas iniciais fontes_coleta execucoes_pipeline oportunidades

Revision ID: 62166d91d15c
Revises: 
Create Date: 2026-12-14 19:41:51.583717

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '62166d91d15c'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ### commands manually written to match the approved model ###

    op.create_table(
        "fontes_coleta",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nome", sa.Text(), nullable=False),
        sa.Column("tipo", sa.Text(), nullable=False),
        sa.Column("url", sa.Text(), nullable=True),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("atualizado_em", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "tipo IN ('portal', 'api')", name="ck_fontes_coleta_tipo"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_fontes_coleta"),
        sa.UniqueConstraint("nome", name="uq_fontes_coleta_nome"),
    )

    op.create_table(
        "execucoes_pipeline",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("fonte_coleta_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column(
            "total_coletadas", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column(
            "total_persistidas", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column("inicio_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fim_em", sa.DateTime(timezone=True), nullable=True),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "status IN ('sucesso', 'falha', 'parcial')",
            name="ck_execucoes_pipeline_status",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_execucoes_pipeline"),
        sa.ForeignKeyConstraint(
            ["fonte_coleta_id"],
            ["fontes_coleta.id"],
            name="fk_execucoes_pipeline_fonte_coleta",
        ),
        sa.UniqueConstraint(
            "id",
            "fonte_coleta_id",
            name="uq_execucoes_pipeline_id_fonte_coleta_id",
        ),
    )

    op.create_table(
        "oportunidades",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("fonte_coleta_id", sa.Integer(), nullable=False),
        sa.Column("execucao_id", sa.Integer(), nullable=False),
        sa.Column("empresa_nome", sa.Text(), nullable=True),
        sa.Column("cargo", sa.Text(), nullable=True),
        sa.Column("localizacao", sa.Text(), nullable=True),
        sa.Column("modalidade", sa.Text(), nullable=True),
        sa.Column("senioridade", sa.Text(), nullable=True),
        sa.Column("salario", sa.Text(), nullable=True),
        sa.Column("beneficios", postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column("hard_skills", postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column("soft_skills", postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column("escolaridade", sa.Text(), nullable=True),
        sa.Column("experiencia", sa.Text(), nullable=True),
        sa.Column("certificacoes", postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column("idiomas", postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column("data_publicacao", sa.Date(), nullable=True),
        sa.Column("link_oportunidade", sa.Text(), nullable=True),
        sa.Column("fonte_id_externa", sa.Text(), nullable=True),
        sa.Column("payload_original", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "ciclo_vida",
            sa.Text(),
            nullable=False,
            server_default="encontrada",
            default="encontrada",
        ),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("atualizado_em", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "ciclo_vida IN ('encontrada', 'ativa', 'possivelmente_encerrada', 'encerrada')",
            name="ck_oportunidades_ciclo_vida",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_oportunidades"),
        sa.ForeignKeyConstraint(
            ["fonte_coleta_id"],
            ["fontes_coleta.id"],
            name="fk_oportunidades_fonte_coleta",
        ),
        sa.ForeignKeyConstraint(
            ["execucao_id", "fonte_coleta_id"],
            ["execucoes_pipeline.id", "execucoes_pipeline.fonte_coleta_id"],
            name="fk_oportunidades_execucao_fonte",
        ),
    )

    op.create_index(
        op.f("ix_execucoes_pipeline_fonte_coleta_id"),
        "execucoes_pipeline",
        ["fonte_coleta_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_oportunidades_fonte_coleta_id"),
        "oportunidades",
        ["fonte_coleta_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_oportunidades_execucao_id"),
        "oportunidades",
        ["execucao_id"],
        unique=False,
    )


def downgrade() -> None:
    # ### commands manually written to match the approved model ###

    op.drop_index(
        op.f("ix_oportunidades_execucao_id"), table_name="oportunidades"
    )
    op.drop_index(
        op.f("ix_oportunidades_fonte_coleta_id"), table_name="oportunidades"
    )
    op.drop_index(
        op.f("ix_execucoes_pipeline_fonte_coleta_id"),
        table_name="execucoes_pipeline",
    )
    op.drop_table("oportunidades")
    op.drop_table("execucoes_pipeline")
    op.drop_table("fontes_coleta")
