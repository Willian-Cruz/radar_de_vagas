"""Modelos SQLAlchemy das três tabelas aprovadas."""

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
    ativo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default="now()"
    )
    atualizado_em: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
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
    total_coletadas: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )
    total_persistidas: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )
    inicio_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    fim_em: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default="now()"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('sucesso', 'falha', 'parcial')",
            name="ck_execucoes_pipeline_status",
        ),
        UniqueConstraint(
            "id", "fonte_coleta_id", name="uq_execucoes_pipeline_id_fonte_coleta_id"
        ),
        Index("ix_execucoes_pipeline_fonte_coleta_id", "fonte_coleta_id"),
    )


class Oportunidade(Base):
    """Oportunidade profissional coletada, com campos normalizados e payload original."""

    __tablename__ = "oportunidades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fonte_coleta_id: Mapped[int] = mapped_column(Integer, nullable=False)
    execucao_id: Mapped[int] = mapped_column(Integer, nullable=False)
    empresa_nome: Mapped[str | None] = mapped_column(Text, nullable=True)
    cargo: Mapped[str | None] = mapped_column(Text, nullable=True)
    localizacao: Mapped[str | None] = mapped_column(Text, nullable=True)
    modalidade: Mapped[str | None] = mapped_column(Text, nullable=True)
    senioridade: Mapped[str | None] = mapped_column(Text, nullable=True)
    salario: Mapped[str | None] = mapped_column(Text, nullable=True)
    beneficios: Mapped[list[str] | None] = mapped_column(
        ARRAY(Text), nullable=True
    )
    hard_skills: Mapped[list[str] | None] = mapped_column(
        ARRAY(Text), nullable=True
    )
    soft_skills: Mapped[list[str] | None] = mapped_column(
        ARRAY(Text), nullable=True
    )
    escolaridade: Mapped[str | None] = mapped_column(Text, nullable=True)
    experiencia: Mapped[str | None] = mapped_column(Text, nullable=True)
    certificacoes: Mapped[list[str] | None] = mapped_column(
        ARRAY(Text), nullable=True
    )
    idiomas: Mapped[list[str] | None] = mapped_column(ARRAY(Text), nullable=True)
    data_publicacao: Mapped[date | None] = mapped_column(Date, nullable=True)
    link_oportunidade: Mapped[str | None] = mapped_column(Text, nullable=True)
    fonte_id_externa: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload_original: Mapped[dict] = mapped_column(JSONB, nullable=False)
    ciclo_vida: Mapped[str] = mapped_column(
        Text, nullable=False, default="encontrada", server_default="encontrada"
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default="now()"
    )
    atualizado_em: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["fonte_coleta_id"],
            ["fontes_coleta.id"],
            name="fk_oportunidades_fonte_coleta",
        ),
        ForeignKeyConstraint(
            ["execucao_id", "fonte_coleta_id"],
            ["execucoes_pipeline.id", "execucoes_pipeline.fonte_coleta_id"],
            name="fk_oportunidades_execucao_fonte",
        ),
        CheckConstraint(
            "ciclo_vida IN ('encontrada', 'ativa', 'possivelmente_encerrada', 'encerrada')",
            name="ck_oportunidades_ciclo_vida",
        ),
        Index("ix_oportunidades_fonte_coleta_id", "fonte_coleta_id"),
        Index("ix_oportunidades_execucao_id", "execucao_id"),
    )
