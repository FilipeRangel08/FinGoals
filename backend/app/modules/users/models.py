"""
👤 Model User — contas de acesso.

O usuário deixa de ser dono direto de metas/transações (isso é do household);
aqui fica só a identidade de acesso. Hash de senha em Argon2id (pwdlib).
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base, TimestampMixin, UUIDMixin


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
