from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.client_ip import get_client_ip
from app.db import get_db
from app.schemas import ReportCreate, ReportOut
from app.services import RateLimitedError, UnknownRailError, submit_report

router = APIRouter(prefix="/api", tags=["reports"])


@router.post("/reports", response_model=ReportOut, status_code=201)
async def create_report(
    payload: ReportCreate, request: Request, session: AsyncSession = Depends(get_db)
):
    try:
        report = await submit_report(
            session,
            rail_slug=payload.rail_slug,
            status=payload.status,
            channel=payload.channel,
            ip_address=get_client_ip(request),
        )
    except RateLimitedError:
        raise HTTPException(
            status_code=429, detail="Too many reports from this IP, try again shortly."
        )
    except UnknownRailError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown rail '{exc.rail_slug}'")

    return ReportOut(
        id=report.id,
        rail_slug=payload.rail_slug,
        status=report.status,
        channel=report.channel,
    )
