"""The fixed list of rails RailCheck tracks at launch.

Read by the Alembic data migration that populates the `rails` table. Kept as
plain data (not an admin UI) because the doc scopes accounts/admin tooling out
of v1 — adding a rail later is a one-line addition here plus a new migration.
"""

from app.models import RailKind

RAILS: list[tuple[str, str, RailKind]] = [
    ("gtbank", "GTBank", RailKind.BANK),
    ("access", "Access Bank", RailKind.BANK),
    ("zenith", "Zenith Bank", RailKind.BANK),
    ("uba", "UBA", RailKind.BANK),
    ("firstbank", "First Bank", RailKind.BANK),
    ("fidelity", "Fidelity Bank", RailKind.BANK),
    ("union", "Union Bank", RailKind.BANK),
    ("sterling", "Sterling Bank", RailKind.BANK),
    ("wema", "Wema Bank", RailKind.BANK),
    ("stanbic", "Stanbic IBTC", RailKind.BANK),
    ("fcmb", "FCMB", RailKind.BANK),
    ("ecobank", "Ecobank", RailKind.BANK),
    ("polaris", "Polaris Bank", RailKind.BANK),
    ("keystone", "Keystone Bank", RailKind.BANK),
    ("unity", "Unity Bank", RailKind.BANK),
    ("providus", "Providus Bank", RailKind.BANK),
    ("heritage", "Heritage Bank", RailKind.BANK),
    ("jaiz", "Jaiz Bank", RailKind.BANK),
    ("globus", "Globus Bank", RailKind.BANK),
    ("opay", "OPay", RailKind.FINTECH),
    ("moniepoint", "Moniepoint", RailKind.FINTECH),
    ("palmpay", "PalmPay", RailKind.FINTECH),
    ("kuda", "Kuda", RailKind.FINTECH),
    ("paga", "Paga", RailKind.FINTECH),
    ("baxi", "Baxi", RailKind.FINTECH),
]
