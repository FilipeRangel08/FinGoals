"""
🏠 Models Household e HouseholdMember — o núcleo do tenant.

`Household` é o agregado raiz (dono de todo dado financeiro).
`HouseholdMember` vincula usuários ao household com papel e status.
"""

import uuid

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    Uuid,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base, TimestampMixin, UUIDMixin


class Household(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "households"

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    settlement_currency: Mapped[str] = mapped_column(
        String(3), server_default="BRL", nullable=False
    )
    # SET NULL: o household sobrevive à exclusão do criador (o dado é do casal).
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )


class HouseholdMember(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "household_members"

    household_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("households.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # owner | partner
    status: Mapped[str] = mapped_column(
        String(20), server_default="active", nullable=False
    )  # active | invited | left | removed
    income_share_visible: Mapped[bool] = mapped_column(
        server_default=text("true"), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("household_id", "user_id", name="uq_household_member"),
        CheckConstraint("role in ('owner', 'partner')", name="ck_member_role"),
        CheckConstraint(
            "status in ('active', 'invited', 'left', 'removed')", name="ck_member_status"
        ),
        # No máximo 1 household ATIVO por usuário (invariante "1 household por vez").
        Index(
            "uq_active_membership_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
    )
