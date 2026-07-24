from sqlalchemy import and_, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Rail, Report, ReportStatus
from app.schemas import RailStatus

DEGRADED_THRESHOLD = 0.2
DOWN_THRESHOLD = 0.5

_CUTOFF_1H = text("now() - interval '1 hour'")
_CUTOFF_24H = text("now() - interval '24 hours'")


def _traffic_light(failed: int, delayed: int, total: int) -> str:
    if total == 0:
        return "unknown"
    score = (failed + 0.5 * delayed) / total
    if score >= DOWN_THRESHOLD:
        return "down"
    if score >= DEGRADED_THRESHOLD:
        return "degraded"
    return "healthy"


async def get_rail_statuses(session: AsyncSession) -> list[RailStatus]:
    """One query, conditional aggregation: the 24h window is the join
    universe, the 1h counts are a FILTER subset of it, so both windows come
    back per rail without hitting the reports table twice."""
    stmt = (
        select(
            Rail.slug,
            Rail.name,
            Rail.kind,
            func.count(Report.id)
            .filter(Report.created_at >= _CUTOFF_1H)
            .label("total_1h"),
            func.count(Report.id)
            .filter(
                and_(
                    Report.created_at >= _CUTOFF_1H,
                    Report.status == ReportStatus.FAILED,
                )
            )
            .label("failed_1h"),
            func.count(Report.id)
            .filter(
                and_(
                    Report.created_at >= _CUTOFF_1H,
                    Report.status == ReportStatus.DELAYED,
                )
            )
            .label("delayed_1h"),
            func.count(Report.id).label("total_24h"),
            func.count(Report.id)
            .filter(Report.status == ReportStatus.FAILED)
            .label("failed_24h"),
            func.count(Report.id)
            .filter(Report.status == ReportStatus.DELAYED)
            .label("delayed_24h"),
        )
        .select_from(Rail)
        .outerjoin(
            Report, and_(Report.rail_id == Rail.id, Report.created_at >= _CUTOFF_24H)
        )
        .group_by(Rail.id)
        .order_by(Rail.name)
    )

    rows = (await session.execute(stmt)).all()
    return [
        RailStatus(
            slug=row.slug,
            name=row.name,
            kind=row.kind,
            status_1h=_traffic_light(row.failed_1h, row.delayed_1h, row.total_1h),
            status_24h=_traffic_light(row.failed_24h, row.delayed_24h, row.total_24h),
            reports_1h=row.total_1h,
            reports_24h=row.total_24h,
        )
        for row in rows
    ]
