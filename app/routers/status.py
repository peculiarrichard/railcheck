from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.aggregation import get_rail_statuses
from app.db import get_db
from app.schemas import RailStatus

router = APIRouter(prefix="/api", tags=["status"])


@router.get("/status", response_model=list[RailStatus])
async def read_status(session: AsyncSession = Depends(get_db)):
    return await get_rail_statuses(session)
