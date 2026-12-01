"""
Production Repository — Acesso a dados de produção.
======================================================
"""

from typing import Any
from uuid import UUID

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.repository import BaseRepository
from app.modules.production.model import MonthlyProduction
from app.modules.units.model import Unit


class ProductionRepository(BaseRepository[MonthlyProduction]):
    """Repository de produção mensal."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(MonthlyProduction, db)

    async def get_by_unit_month(self, unit_id: UUID, year: int, month: int) -> MonthlyProduction | None:
        query = select(MonthlyProduction).where(
            MonthlyProduction.unit_id == unit_id,
            MonthlyProduction.year == year,
            MonthlyProduction.month == month
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def get_monthly_total(self, year: int, month: int) -> float:
        query = select(func.sum(MonthlyProduction.quantity)).where(
            MonthlyProduction.year == year,
            MonthlyProduction.month == month
        )
        result = await self.db.execute(query)
        return float(result.scalar() or 0.0)

    async def get_unit_count_in_month(self, year: int, month: int) -> int:
        query = select(func.count(MonthlyProduction.id)).where(
            MonthlyProduction.year == year,
            MonthlyProduction.month == month,
            MonthlyProduction.quantity > 0
        )
        result = await self.db.execute(query)
        return result.scalar() or 0

    async def get_ranking(self, year: int, month: int, limit: int = 10) -> list[dict[str, Any]]:
        query = (
            select(
                MonthlyProduction.unit_id,
                Unit.name.label("unit_name"),
                MonthlyProduction.quantity,
                MonthlyProduction.observations
            )
            .join(Unit, MonthlyProduction.unit_id == Unit.id)
            .where(
                MonthlyProduction.year == year,
                MonthlyProduction.month == month
            )
            .order_by(desc(MonthlyProduction.quantity))
            .limit(limit)
        )
        result = await self.db.execute(query)

        ranking = []
        for i, row in enumerate(result.all(), start=1):
            ranking.append({
                "position": i,
                "unit_id": row.unit_id,
                "unit_name": row.unit_name,
                "quantity": float(row.quantity),
                "observations": row.observations
            })
        return ranking

    async def get_monthly_totals_range(self, start_year: int, start_month: int, end_year: int, end_month: int) -> list[dict[str, Any]]:
        query = (
            select(
                MonthlyProduction.year,
                MonthlyProduction.month,
                func.sum(MonthlyProduction.quantity).label("total")
            )
            .where(
                or_(
                    and_(MonthlyProduction.year == start_year, MonthlyProduction.month >= start_month),
                    and_(MonthlyProduction.year == end_year, MonthlyProduction.month <= end_month),
                    and_(MonthlyProduction.year > start_year, MonthlyProduction.year < end_year)
                )
            )
            .group_by(MonthlyProduction.year, MonthlyProduction.month)
            .order_by(MonthlyProduction.year, MonthlyProduction.month)
        )
        result = await self.db.execute(query)
        return [{"year": row.year, "month": row.month, "total": row.total or 0} for row in result.all()]
