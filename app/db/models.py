"""Modelos SQLAlchemy das quatro tabelas aprovadas (modelo v2)."""

from datetime import date, datetime

from sqlalchemy import (
    ARRAY,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    false,
    func,
    true,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class FonteColeta(Base):
    """Cadastro e identificação das fontes de coleta (portais, APIs)."""

    __tablename__ = "fontes_coleta"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    tipo: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    ativo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
    # Fonte sintética (fixture). Fontes reais permanecem com FALSE.
    sintetica: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    atualizado_em: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("tipo IN ('portal', 'api')", name="ck_fontes_coleta_tipo"),
    )


class ExecucaoPipeline(Base):
    """Registro de cada execução do pipeline de coleta."""

    __tablename__ = "execucoes_pipeline"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fonte_coleta_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("fontes_coleta.id", name="fk_execucoes_pipeline_fonte_coleta"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(Text, nullable=False)
    # Ambiente em que a execução rodou (APP_ENV): dev, test ou prod.
    ambiente: Mapped[str] = mapped_column(Text, nullable=False)
    total_coletadas: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )
    total_persistidas: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )
    inicio_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    fim_em: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    versao_codigo: Mapped[str | None] = mapped_column(Text, nullable=True)
    parametros: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    erro_resumo: Mapped[str | None] = mapped_column(Text, nullable=True)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('em_execucao', 'sucesso', 'falha', 'parcial')",
            name="ck_execucoes_pipeline_status",
        ),
        CheckConstraint(
            "ambiente IN ('dev', 'test', 'prod')",
            name="ck_execucoes_pipeline_ambiente",
        ),
        CheckConstraint(
            "fim_em IS NULL OR fim_em >= inicio_em",
            name="ck_execucoes_pipeline_fim_apos_inicio",
        ),
        CheckConstraint(
            "total_persistidas <= total_coletadas",
            name="ck_execucoes_pipeline_persistidas_ate_coletadas",
        ),
        CheckConstraint(
            "(status = 'em_execucao') = (fim_em IS NULL)",
            name="ck_execucoes_pipeline_status_fim",
        ),
        UniqueConstraint(
            "id", "fonte_coleta_id", name="uq_execucoes_pipeline_id_fonte_coleta_id"
        ),
        Index("ix_execucoes_pipeline_fonte_coleta_id", "fonte_coleta_id"),
    )


class Oportunidade(Base):
    """Oportunidade profissional coletada, com campos normalizados e payload original.

    A identidade técnica é (fonte_coleta_id, fonte_id_externa). O payload_original
    é o primeiro payload recebido; as demais observações ficam em
    ``ObservacaoOportunidade``.
    """

    __tablename__ = "oportunidades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fonte_coleta_id: Mapped[int] = mapped_column(Integer, nullable=False)
    # Execução em que a oportunidade foi vista pela primeira vez.
    primeira_execucao_id: Mapped[int] = mapped_column(Integer, nullable=False)
    empresa_nome: Mapped[str | None] = mapped_column(Text, nullable=True)
    cargo: Mapped[str | None] = mapped_column(Text, nullable=True)
    localizacao: Mapped[str | None] = mapped_column(Text, nullable=True)
    modalidade: Mapped[str | None] = mapped_column(Text, nullable=True)
    senioridade: Mapped[str | None] = mapped_column(Text, nullable=True)
    salario: Mapped[str | None] = mapped_column(Text, nullable=True)
    beneficios: Mapped[list[str] | None] = mapped_column(ARRAY(Text), nullable=True)
    hard_skills: Mapped[list[str] | None] = mapped_column(ARRAY(Text), nullable=True)
    soft_skills: Mapped[list[str] | None] = mapped_column(ARRAY(Text), nullable=True)
    escolaridade: Mapped[str | None] = mapped_column(Text, nullable=True)
    experiencia: Mapped[str | None] = mapped_column(Text, nullable=True)
    certificacoes: Mapped[list[str] | None] = mapped_column(
        ARRAY(Text), nullable=True
    )
    idiomas: Mapped[list[str] | None] = mapped_column(ARRAY(Text), nullable=True)
    data_publicacao: Mapped[date | None] = mapped_column(Date, nullable=True)
    link_oportunidade: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Identificador da vaga na fonte (ou derivado do link canônico).
    fonte_id_externa: Mapped[str] = mapped_column(Text, nullable=False)
    payload_original: Mapped[dict] = mapped_column(JSONB, nullable=False)
    ciclo_vida: Mapped[str] = mapped_column(
        Text, nullable=False, default="encontrada", server_default="encontrada"
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    atualizado_em: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=func.now()
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["fonte_coleta_id"],
            ["fontes_coleta.id"],
            name="fk_oportunidades_fonte_coleta",
        ),
        ForeignKeyConstraint(
            ["primeira_execucao_id", "fonte_coleta_id"],
            ["execucoes_pipeline.id", "execucoes_pipeline.fonte_coleta_id"],
            name="fk_oportunidades_primeira_execucao_fonte",
        ),
        CheckConstraint(
            "ciclo_vida IN ('encontrada', 'ativa', 'possivelmente_encerrada', 'encerrada')",
            name="ck_oportunidades_ciclo_vida",
        ),
        UniqueConstraint(
            "fonte_coleta_id",
            "fonte_id_externa",
            name="uq_oportunidades_fonte_coleta_id_fonte_id_externa",
        ),
        UniqueConstraint(
            "id", "fonte_coleta_id", name="uq_oportunidades_id_fonte_coleta_id"
        ),
        Index("ix_oportunidades_fonte_coleta_id", "fonte_coleta_id"),
        Index("ix_oportunidades_primeira_execucao_id", "primeira_execucao_id"),
    )


class ObservacaoOportunidade(Base):
    """Registro append-only de cada vez que uma oportunidade é vista em uma execução.

    ``payload_original`` só é preenchido quando o hash difere do da observação
    anterior; a primeira observação deixa o campo nulo, pois o conteúdo é o
    ``payload_original`` da própria oportunidade.
    """

    __tablename__ = "observacoes_oportunidade"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    oportunidade_id: Mapped[int] = mapped_column(Integer, nullable=False)
    execucao_id: Mapped[int] = mapped_column(Integer, nullable=False)
    fonte_coleta_id: Mapped[int] = mapped_column(Integer, nullable=False)
    observado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    payload_hash: Mapped[str] = mapped_column(Text, nullable=False)
    payload_original: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ["oportunidade_id", "fonte_coleta_id"],
            ["oportunidades.id", "oportunidades.fonte_coleta_id"],
            name="fk_observacoes_oportunidade_oportunidade_fonte",
        ),
        ForeignKeyConstraint(
            ["execucao_id", "fonte_coleta_id"],
            ["execucoes_pipeline.id", "execucoes_pipeline.fonte_coleta_id"],
            name="fk_observacoes_oportunidade_execucao_fonte",
        ),
        CheckConstraint(
            "payload_hash ~ '^[0-9a-f]{64}$'",
            name="ck_observacoes_oportunidade_payload_hash",
        ),
        UniqueConstraint(
            "oportunidade_id",
            "execucao_id",
            name="uq_observacoes_oportunidade_oportunidade_id_execucao_id",
        ),
        Index("ix_observacoes_oportunidade_execucao_id", "execucao_id"),
    )
