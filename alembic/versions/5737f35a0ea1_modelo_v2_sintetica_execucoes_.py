"""modelo v2 sintetica execucoes identidade observacoes

Revision ID: 5737f35a0ea1
Revises: 62166d91d15c
Create Date: 2026-12-14 22:14:10.315143

Implementa o modelo v2 aprovado (docs/implementation/proposta-modelagem-dados-v2.md):

- fontes_coleta.sintetica;
- execucoes_pipeline: status em_execucao, ambiente, versao_codigo, parametros,
  erro_resumo e CHECKs de coerência;
- oportunidades: execucao_id -> primeira_execucao_id, fonte_id_externa NOT NULL,
  identidade técnica (fonte_coleta_id, fonte_id_externa);
- nova tabela observacoes_oportunidade (append-only).

Pré-condição: execucoes_pipeline e oportunidades vazias, pois ``ambiente`` e
``fonte_id_externa`` passam a NOT NULL sem valor padrão.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "5737f35a0ea1"
down_revision = "62166d91d15c"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --- fontes_coleta ---
    op.add_column(
        "fontes_coleta",
        sa.Column(
            "sintetica", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )

    # --- execucoes_pipeline ---
    op.drop_constraint(
        "ck_execucoes_pipeline_status", "execucoes_pipeline", type_="check"
    )
    op.create_check_constraint(
        "ck_execucoes_pipeline_status",
        "execucoes_pipeline",
        "status IN ('em_execucao', 'sucesso', 'falha', 'parcial')",
    )
    op.add_column(
        "execucoes_pipeline", sa.Column("ambiente", sa.Text(), nullable=False)
    )
    op.add_column(
        "execucoes_pipeline", sa.Column("versao_codigo", sa.Text(), nullable=True)
    )
    op.add_column(
        "execucoes_pipeline",
        sa.Column("parametros", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column(
        "execucoes_pipeline", sa.Column("erro_resumo", sa.Text(), nullable=True)
    )
    op.alter_column(
        "execucoes_pipeline",
        "inicio_em",
        existing_type=sa.DateTime(timezone=True),
        server_default=sa.text("now()"),
        existing_nullable=False,
    )
    op.create_check_constraint(
        "ck_execucoes_pipeline_ambiente",
        "execucoes_pipeline",
        "ambiente IN ('dev', 'test', 'prod')",
    )
    op.create_check_constraint(
        "ck_execucoes_pipeline_fim_apos_inicio",
        "execucoes_pipeline",
        "fim_em IS NULL OR fim_em >= inicio_em",
    )
    op.create_check_constraint(
        "ck_execucoes_pipeline_persistidas_ate_coletadas",
        "execucoes_pipeline",
        "total_persistidas <= total_coletadas",
    )
    op.create_check_constraint(
        "ck_execucoes_pipeline_status_fim",
        "execucoes_pipeline",
        "(status = 'em_execucao') = (fim_em IS NULL)",
    )

    # --- oportunidades ---
    op.drop_constraint(
        "fk_oportunidades_execucao_fonte", "oportunidades", type_="foreignkey"
    )
    op.drop_index("ix_oportunidades_execucao_id", table_name="oportunidades")
    op.alter_column(
        "oportunidades", "execucao_id", new_column_name="primeira_execucao_id"
    )
    op.create_foreign_key(
        "fk_oportunidades_primeira_execucao_fonte",
        "oportunidades",
        "execucoes_pipeline",
        ["primeira_execucao_id", "fonte_coleta_id"],
        ["id", "fonte_coleta_id"],
    )
    op.create_index(
        "ix_oportunidades_primeira_execucao_id",
        "oportunidades",
        ["primeira_execucao_id"],
    )
    op.alter_column(
        "oportunidades",
        "fonte_id_externa",
        existing_type=sa.Text(),
        nullable=False,
    )
    op.create_unique_constraint(
        "uq_oportunidades_fonte_coleta_id_fonte_id_externa",
        "oportunidades",
        ["fonte_coleta_id", "fonte_id_externa"],
    )
    op.create_unique_constraint(
        "uq_oportunidades_id_fonte_coleta_id",
        "oportunidades",
        ["id", "fonte_coleta_id"],
    )

    # --- observacoes_oportunidade ---
    op.create_table(
        "observacoes_oportunidade",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("oportunidade_id", sa.Integer(), nullable=False),
        sa.Column("execucao_id", sa.Integer(), nullable=False),
        sa.Column("fonte_coleta_id", sa.Integer(), nullable=False),
        sa.Column(
            "observado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("payload_hash", sa.Text(), nullable=False),
        sa.Column(
            "payload_original",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_observacoes_oportunidade"),
        sa.ForeignKeyConstraint(
            ["oportunidade_id", "fonte_coleta_id"],
            ["oportunidades.id", "oportunidades.fonte_coleta_id"],
            name="fk_observacoes_oportunidade_oportunidade_fonte",
        ),
        sa.ForeignKeyConstraint(
            ["execucao_id", "fonte_coleta_id"],
            ["execucoes_pipeline.id", "execucoes_pipeline.fonte_coleta_id"],
            name="fk_observacoes_oportunidade_execucao_fonte",
        ),
        sa.CheckConstraint(
            "payload_hash ~ '^[0-9a-f]{64}$'",
            name="ck_observacoes_oportunidade_payload_hash",
        ),
        sa.UniqueConstraint(
            "oportunidade_id",
            "execucao_id",
            name="uq_observacoes_oportunidade_oportunidade_id_execucao_id",
        ),
    )
    op.create_index(
        "ix_observacoes_oportunidade_execucao_id",
        "observacoes_oportunidade",
        ["execucao_id"],
    )


def downgrade() -> None:
    # --- observacoes_oportunidade ---
    op.drop_index(
        "ix_observacoes_oportunidade_execucao_id",
        table_name="observacoes_oportunidade",
    )
    op.drop_table("observacoes_oportunidade")

    # --- oportunidades ---
    op.drop_constraint(
        "uq_oportunidades_id_fonte_coleta_id", "oportunidades", type_="unique"
    )
    op.drop_constraint(
        "uq_oportunidades_fonte_coleta_id_fonte_id_externa",
        "oportunidades",
        type_="unique",
    )
    op.alter_column(
        "oportunidades",
        "fonte_id_externa",
        existing_type=sa.Text(),
        nullable=True,
    )
    op.drop_index("ix_oportunidades_primeira_execucao_id", table_name="oportunidades")
    op.drop_constraint(
        "fk_oportunidades_primeira_execucao_fonte",
        "oportunidades",
        type_="foreignkey",
    )
    op.alter_column(
        "oportunidades", "primeira_execucao_id", new_column_name="execucao_id"
    )
    op.create_index(
        "ix_oportunidades_execucao_id", "oportunidades", ["execucao_id"]
    )
    op.create_foreign_key(
        "fk_oportunidades_execucao_fonte",
        "oportunidades",
        "execucoes_pipeline",
        ["execucao_id", "fonte_coleta_id"],
        ["id", "fonte_coleta_id"],
    )

    # --- execucoes_pipeline ---
    op.drop_constraint(
        "ck_execucoes_pipeline_status_fim", "execucoes_pipeline", type_="check"
    )
    op.drop_constraint(
        "ck_execucoes_pipeline_persistidas_ate_coletadas",
        "execucoes_pipeline",
        type_="check",
    )
    op.drop_constraint(
        "ck_execucoes_pipeline_fim_apos_inicio", "execucoes_pipeline", type_="check"
    )
    op.drop_constraint(
        "ck_execucoes_pipeline_ambiente", "execucoes_pipeline", type_="check"
    )
    op.alter_column(
        "execucoes_pipeline",
        "inicio_em",
        existing_type=sa.DateTime(timezone=True),
        server_default=None,
        existing_nullable=False,
    )
    op.drop_column("execucoes_pipeline", "erro_resumo")
    op.drop_column("execucoes_pipeline", "parametros")
    op.drop_column("execucoes_pipeline", "versao_codigo")
    op.drop_column("execucoes_pipeline", "ambiente")
    op.drop_constraint(
        "ck_execucoes_pipeline_status", "execucoes_pipeline", type_="check"
    )
    op.create_check_constraint(
        "ck_execucoes_pipeline_status",
        "execucoes_pipeline",
        "status IN ('sucesso', 'falha', 'parcial')",
    )

    # --- fontes_coleta ---
    op.drop_column("fontes_coleta", "sintetica")
