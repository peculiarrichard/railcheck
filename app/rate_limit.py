from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Report


async def is_rate_limited(session: AsyncSession, ip_address: str) -> bool:
    cutoff = text("now() - (:secs * interval '1 second')").bindparams(
        secs=settings.rate_limit_window_seconds
    )
    stmt = (
        select(Report.id)
        .where(Report.ip_address == ip_address, Report.created_at >= cutoff)
        .limit(1)
    )
    return (await session.execute(stmt)).first() is not None
