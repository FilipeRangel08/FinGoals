"""Endpoints de households — /households."""

from fastapi import APIRouter

from app.modules.auth.dependencies import CurrentHousehold
from app.modules.households.schemas import HouseholdRead

router = APIRouter(prefix="/households", tags=["households"])


@router.get("/me")
async def current_household(household: CurrentHousehold) -> HouseholdRead:
    """Retorna o household ativo do usuário autenticado."""
    return HouseholdRead.model_validate(household)
