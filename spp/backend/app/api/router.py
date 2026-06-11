from datetime import date as DateType

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

import redis.asyncio as aioredis

from app.core.database import get_db
from app.core.redis_client import get_redis
from app.core.ws_manager import manager
from app.schemas.schemas import (
    AvailableDatesResponse,
    TreeResponse,
    DistributeRequest,
    DistributeResponse,
    SaveCalculationRequest,
    CalculationResultSchema,
    SavedListResponse,
)
from app.services import spp_service
from app.services.excel_service import generate_excel

router = APIRouter(prefix="/api/v1")


@router.get("/spp/dates", response_model=AvailableDatesResponse)
async def get_dates(db: AsyncSession = Depends(get_db)):
    dates = await spp_service.get_available_dates(db)
    return AvailableDatesResponse(dates=dates)


@router.get("/spp/tree", response_model=TreeResponse)
async def get_tree(at_date: DateType, db: AsyncSession = Depends(get_db)):
    nodes = await spp_service.get_tree_at_date(db, at_date)
    return TreeResponse(date=at_date, nodes=nodes)


@router.post("/distribution/run", response_model=DistributeResponse)
async def run_distribution(
    payload: DistributeRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    result = await spp_service.run_distribution(
        db=db,
        redis=redis,
        selected_ids=payload.selected_ids,
        total_amount=payload.total_amount,
        spp_date=payload.spp_date,
        session_id=payload.session_id,
    )
    return DistributeResponse(**result)


@router.post("/distribution/save", response_model=CalculationResultSchema)
async def save_distribution(
    payload: SaveCalculationRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    try:
        record = await spp_service.save_to_db(db, redis, payload.redis_key, payload.session_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    await manager.broadcast_to_session(
        payload.session_id,
        {
            "event": "calculation_saved",
            "id": str(record.id),
            "total_amount": str(record.total_amount),
            "spp_valid_date": record.spp_valid_date.isoformat(),
            "created_at": record.created_at.isoformat(),
            "status": record.status,
            "snapshot": record.snapshot,
        },
    )

    return record


@router.get("/calculations", response_model=SavedListResponse)
async def list_calculations(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    items = await spp_service.get_saved_list(db, session_id)
    return SavedListResponse(items=items)


@router.get("/calculations/{calc_id}", response_model=CalculationResultSchema)
async def get_calculation(calc_id: str, db: AsyncSession = Depends(get_db)):
    record = await spp_service.get_calculation_by_id(db, calc_id)
    if not record:
        raise HTTPException(status_code=404, detail="Calculation not found")
    return record


@router.get("/calculations/{calc_id}/export")
async def export_excel(calc_id: str, db: AsyncSession = Depends(get_db)):
    record = await spp_service.get_calculation_by_id(db, calc_id)
    if not record:
        raise HTTPException(status_code=404, detail="Calculation not found")

    xlsx_bytes = generate_excel(record.snapshot)
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="spp_{calc_id[:8]}.xlsx"'},
    )


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(session_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(session_id, websocket)
