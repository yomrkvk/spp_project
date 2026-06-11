from datetime import date
from decimal import Decimal
from typing import Any
import json
import uuid

from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import redis.asyncio as aioredis

from app.models.models import SppNode, Department, SppDepartmentLink, CalculationResult
from app.services.distribution import build_tree, distribute
from app.core.config import settings


async def get_available_dates(db: AsyncSession) -> list[date]:
    result = await db.execute(
        select(SppNode.valid_from)
        .distinct()
        .order_by(SppNode.valid_from.desc())
    )
    return [row[0] for row in result.fetchall()]


async def get_tree_at_date(db: AsyncSession, at_date: date) -> list[dict[str, Any]]:
    """
    Возвращает срез дерева СПП на указанную дату.
    Актуальны узлы, у которых valid_from <= at_date AND (valid_to IS NULL OR valid_to > at_date).
    """
    stmt = (
        select(SppNode)
        .where(
            SppNode.valid_from <= at_date,
            or_(SppNode.valid_to.is_(None), SppNode.valid_to > at_date),
        )
        .options(
            selectinload(SppNode.spp_links).selectinload(SppDepartmentLink.department)
        )
        .order_by(SppNode.level, SppNode.code)
    )
    result = await db.execute(stmt)
    nodes = result.scalars().all()

    flat = []
    for node in nodes:
        flat.append({
            "id": node.id,
            "business_key": node.business_key,
            "parent_business_key": node.parent_business_key,
            "code": node.code,
            "name": node.name,
            "level": node.level,
            "is_active": node.is_active,
            "valid_from": node.valid_from.isoformat(),
            "valid_to": node.valid_to.isoformat() if node.valid_to else None,
            "departments": [
                {"id": link.department.id, "code": link.department.code, "name": link.department.name}
                for link in node.spp_links
            ],
        })

    return build_tree(flat)


async def run_distribution(
    db: AsyncSession,
    redis: aioredis.Redis,
    selected_ids: list[int],
    total_amount: Decimal,
    spp_date: date,
    session_id: str,
) -> dict[str, Any]:
    tree = await get_tree_at_date(db, spp_date)
    result_tree = distribute(tree, selected_ids, total_amount)

    redis_key = f"calc:{session_id}:{uuid.uuid4().hex}"
    payload = {
        "redis_key": redis_key,
        "session_id": session_id,
        "total_amount": str(total_amount),
        "spp_date": spp_date.isoformat(),
        "nodes": result_tree,
    }
    await redis.setex(redis_key, settings.redis_ttl, json.dumps(payload, default=str))

    return {"redis_key": redis_key, "nodes": result_tree, "total_amount": total_amount}


async def save_to_db(
    db: AsyncSession,
    redis: aioredis.Redis,
    redis_key: str,
    session_id: str,
) -> CalculationResult:
    raw = await redis.get(redis_key)
    if not raw:
        raise ValueError("Redis key not found or expired")

    data = json.loads(raw)

    record = CalculationResult(
        session_id=session_id,
        total_amount=Decimal(data["total_amount"]),
        snapshot=data,
        spp_valid_date=date.fromisoformat(data["spp_date"]),
        status="saved",
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


async def get_saved_list(db: AsyncSession, session_id: str) -> list[CalculationResult]:
    result = await db.execute(
        select(CalculationResult)
        .where(CalculationResult.session_id == session_id)
        .order_by(CalculationResult.created_at.desc())
    )
    return result.scalars().all()


async def get_calculation_by_id(db: AsyncSession, calc_id: str) -> CalculationResult | None:
    try:
        uid = uuid.UUID(calc_id)
    except ValueError:
        return None
    result = await db.execute(
        select(CalculationResult).where(CalculationResult.id == uid)
    )
    return result.scalar_one_or_none()
