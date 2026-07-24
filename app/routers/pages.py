from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.aggregation import get_rail_statuses
from app.client_ip import get_client_ip
from app.db import get_db
from app.models import Channel, ReportStatus
from app.services import RateLimitedError, UnknownRailError, submit_report

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
async def board(
    request: Request, flash: str | None = None, session: AsyncSession = Depends(get_db)
):
    rails = await get_rail_statuses(session)
    return templates.TemplateResponse(
        request=request,
        name="board.html",
        context={
            "rails": rails,
            "flash": flash,
            "statuses": [s.value for s in ReportStatus],
            "channels": [c.value for c in Channel],
        },
    )


@router.post("/reports")
async def submit_report_form(
    request: Request,
    rail_slug: Annotated[str, Form()],
    status: Annotated[ReportStatus, Form()],
    channel: Annotated[Channel | None, Form()] = None,
    session: AsyncSession = Depends(get_db),
):
    try:
        await submit_report(
            session,
            rail_slug=rail_slug,
            status=status,
            channel=channel,
            ip_address=get_client_ip(request),
        )
    except RateLimitedError:
        return RedirectResponse(url="/?flash=rate_limited", status_code=303)
    except UnknownRailError:
        return RedirectResponse(url="/?flash=unknown_rail", status_code=303)

    return RedirectResponse(url="/?flash=ok", status_code=303)
