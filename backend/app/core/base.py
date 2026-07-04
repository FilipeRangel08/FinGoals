"""
🧱 Base declarativa e mixins — FinGoals
=======================================
Toda tabela herda de `Base` e dos mixins que dão as colunas transversais
(id UUID, timestamps, soft delete). O `HouseholdScopedMixin` adiciona o
`household_id` que particiona os dados por casal (usado pelas tabelas de
domínio a partir da Fase 3).
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Uuid, func
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


class Base(DeclarativeBase):
    """Base declarativa de todos os models."""


class UUIDMixin:
    """PK UUID gerada no cliente (default uuid4) — amigável a offline-first."""

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)


class TimestampMixin:
    """`created_at` / `updated_at` em UTC. `updated_at` serve de cursor de sync."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class SoftDeleteMixin:
    """Soft delete: nunca apagar de fato tabelas financeiras."""

    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class HouseholdScopedMixin:
    """Adiciona `household_id` (FK + índice). Base do isolamento multi-tenant."""

    @declared_attr
    def household_id(cls) -> Mapped[uuid.UUID]:  # noqa: N805 — declared_attr usa cls
        return mapped_column(
            Uuid,
            ForeignKey("households.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
