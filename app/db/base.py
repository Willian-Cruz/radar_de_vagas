"""Base declarativa dos modelos SQLAlchemy."""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Convenção de nomes para constraints e índices sem nome explícito.
# Constraints CHECK, chaves estrangeiras compostas e demais restrições do
# projeto recebem nomes explícitos nos modelos.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Classe base para todos os modelos de dados."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
