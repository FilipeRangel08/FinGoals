"""
🧪 Testes de schema/domínio — núcleo do tenant (Fase 1)
=======================================================
Valida que a migration criou as 3 tabelas do núcleo, que os models mapeiam
corretamente (server defaults) e que as constraints load-bearing do núcleo
multi-tenant (FK, UNIQUE, CHECK) são de fato aplicadas pelo banco.

Tudo roda em transação com rollback — não persiste nada no banco.
Pré-requisito: `alembic upgrade head` aplicado (docker compose de pé).
"""

import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.core.database import AsyncSessionLocal, engine
from app.modules.households.models import Household, HouseholdMember
from app.modules.users.models import User

CORE_TABLES = {"users", "households", "household_members"}


async def test_core_tables_exist() -> None:
    """A migration criou users, households e household_members."""
    async with engine.connect() as conn:
        result = await conn.execute(
            text(
                "select table_name from information_schema.tables "
                "where table_schema = 'public' and table_name = any(:names)"
            ),
            {"names": list(CORE_TABLES)},
        )
        found = {row[0] for row in result}
    assert found == CORE_TABLES


async def test_membership_server_defaults() -> None:
    """Cria user → household → member e confere os server defaults."""
    async with AsyncSessionLocal() as session:
        user = User(name="Ana", email="ana-defaults@example.com", password_hash="x")
        session.add(user)
        await session.flush()

        household = Household(name="Ana & Beto", created_by=user.id)
        session.add(household)
        await session.flush()

        member = HouseholdMember(household_id=household.id, user_id=user.id, role="owner")
        session.add(member)
        await session.flush()
        await session.refresh(member)  # traz os server defaults do banco

        assert member.status == "active"
        assert member.income_share_visible is True
        assert member.created_at is not None

        await session.rollback()


async def test_unique_member_rejects_duplicate() -> None:
    """UNIQUE(household_id, user_id): o mesmo usuário não entra 2x no household."""
    async with AsyncSessionLocal() as session:
        user = User(name="Ana", email="ana-unique@example.com", password_hash="x")
        session.add(user)
        await session.flush()
        household = Household(name="Ana & Beto", created_by=user.id)
        session.add(household)
        await session.flush()

        session.add(HouseholdMember(household_id=household.id, user_id=user.id, role="owner"))
        await session.flush()

        session.add(HouseholdMember(household_id=household.id, user_id=user.id, role="partner"))
        with pytest.raises(IntegrityError):
            await session.flush()


async def test_fk_rejects_unknown_user() -> None:
    """FK: household_member com user_id inexistente é rejeitado."""
    async with AsyncSessionLocal() as session:
        user = User(name="Ana", email="ana-fk@example.com", password_hash="x")
        session.add(user)
        await session.flush()
        household = Household(name="Ana & Beto", created_by=user.id)
        session.add(household)
        await session.flush()

        session.add(
            HouseholdMember(household_id=household.id, user_id=uuid.uuid4(), role="owner")
        )
        with pytest.raises(IntegrityError):
            await session.flush()


async def test_check_rejects_invalid_role() -> None:
    """CHECK: role fora de (owner, partner) é rejeitado."""
    async with AsyncSessionLocal() as session:
        user = User(name="Ana", email="ana-check@example.com", password_hash="x")
        session.add(user)
        await session.flush()
        household = Household(name="Ana & Beto", created_by=user.id)
        session.add(household)
        await session.flush()

        session.add(
            HouseholdMember(household_id=household.id, user_id=user.id, role="invalid")
        )
        with pytest.raises(IntegrityError):
            await session.flush()
