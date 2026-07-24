import enum
from datetime import datetime

from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Index, func
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def _by_value(sa_enum: type[enum.Enum]) -> SAEnum:
    """Store enum .value ('failed') in Postgres, not .name ('FAILED'), and
    actually enforce it with a CHECK constraint (SQLAlchemy 2.0 defaults
    create_constraint to False, unlike 1.x)."""
    return SAEnum(
        sa_enum,
        native_enum=False,
        length=16,
        create_constraint=True,
        values_callable=lambda e: [m.value for m in e],
    )


class RailKind(str, enum.Enum):
    BANK = "bank"
    FINTECH = "fintech"


class ReportStatus(str, enum.Enum):
    FAILED = "failed"
    DELAYED = "delayed"
    WORKED = "worked"


class Channel(str, enum.Enum):
    APP = "app"
    USSD = "ussd"
    POS = "pos"


class Rail(Base):
    __tablename__ = "rails"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(unique=True, index=True)
    name: Mapped[str]
    kind: Mapped[RailKind] = mapped_column(_by_value(RailKind))

    reports: Mapped[list["Report"]] = relationship(back_populates="rail")


class Report(Base):
    __tablename__ = "reports"
    __table_args__ = (
        Index("ix_reports_rail_created", "rail_id", "created_at"),
        Index("ix_reports_ip_created", "ip_address", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    rail_id: Mapped[int] = mapped_column(ForeignKey("rails.id"))
    status: Mapped[ReportStatus] = mapped_column(_by_value(ReportStatus))
    channel: Mapped[Channel | None] = mapped_column(_by_value(Channel))
    ip_address: Mapped[str] = mapped_column(INET)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    rail: Mapped[Rail] = relationship(back_populates="reports")
