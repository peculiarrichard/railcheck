from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Channel, Rail, Report, ReportStatus
from app.rate_limit import is_rate_limited


class RateLimitedError(Exception):
    pass


class UnknownRailError(Exception):
    def __init__(self, rail_slug: str):
        self.rail_slug = rail_slug


async def submit_report(
    session: AsyncSession,
    *,
    rail_slug: str,
    status: ReportStatus,
    channel: Channel | None,
    ip_address: str,
) -> Report:
    """The one place a report gets created — shared by the JSON API and the
    HTML form so rate-limiting and validation can't drift between them."""
    if await is_rate_limited(session, ip_address):
        raise RateLimitedError()

    rail = (
        await session.execute(select(Rail).where(Rail.slug == rail_slug))
    ).scalar_one_or_none()
    if rail is None:
        raise UnknownRailError(rail_slug)

    report = Report(
        rail_id=rail.id, status=status, channel=channel, ip_address=ip_address
    )
    session.add(report)
    await session.commit()
    await session.refresh(report)
    return report
