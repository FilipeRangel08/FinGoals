"""
🧪 Testes de schema/domínio — núcleo do tenant (Fase 1)
=======================================================
Valida que a migration criou as 3 tabelas do núcleo e que os models
mapeiam corretamente (FKs, unique, defaults). O roundtrip roda numa
transação com rollback — não persiste nada no banco.

Pré-requisito: `alembic upgrade head` aplicado (docker compose de pé).
"""

from sqlalchemy import text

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


async def test_household_membership_roundtrip() -> None:
    """Cria user → household → member e confere FKs e server defaults."""
    async with AsyncSessionLocal() as session:
        user = User(name="Ana", email="ana-roundtrip@example.com", password_hash="x")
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

        await session.rollback()  # descarta tudo — não polui o banco
