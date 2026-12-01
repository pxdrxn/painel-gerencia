"""Goals Router — Metas por unidade."""
from datetime import date
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import ApiResponse, success_response
from app.database.session import get_db
from app.modules.auth.dependencies import get_current_active_user, require_manager_role
from app.modules.goals.schemas import GoalCreate, GoalUpdate
from app.modules.goals.service import GoalService
from app.modules.users.model import User

router = APIRouter()


@router.get("", response_model=ApiResponse)
async def get_goals(
    year: int = Query(default_factory=lambda: date.today().year),
    month: int = Query(default_factory=lambda: date.today().month),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict[str, Any]:
    service = GoalService(db)
    goals = await service.get_goals(year, month)
    return success_response(data=goals)

@router.post("", response_model=ApiResponse, status_code=201)
async def create_goal(
    data: GoalCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_role),
) -> dict[str, Any]:
    service = GoalService(db)
    goal = await service.create_goal(data)
    return success_response(data={"id": str(goal.id)}, message="Meta definida")

@router.patch("/{goal_id}", response_model=ApiResponse)
async def update_goal(
    goal_id: UUID,
    data: GoalUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_role),
) -> dict[str, Any]:
    service = GoalService(db)
    goal = await service.update_goal(goal_id, data)
    return success_response(data={"id": str(goal.id)}, message="Meta atualizada")
