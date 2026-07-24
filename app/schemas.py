from pydantic import BaseModel

from app.models import Channel, RailKind, ReportStatus


class ReportCreate(BaseModel):
    rail_slug: str
    status: ReportStatus
    channel: Channel | None = None


class ReportOut(BaseModel):
    id: int
    rail_slug: str
    status: ReportStatus
    channel: Channel | None


class RailStatus(BaseModel):
    slug: str
    name: str
    kind: RailKind
    status_1h: str
    status_24h: str
    reports_1h: int
    reports_24h: int
