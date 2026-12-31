"""Konstanta dan fungsi kecil yang dipakai di seluruh aplikasi."""
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Jakarta")
PPN = 0.11
ROLES = {"admin": "Admin", "kasir": "Kasir", "gudang": "Admin Gudang"}
ROLE_FROM_LABEL = {v: k for k, v in ROLES.items()}
DEFAULT_HOME = {"admin": "dashboard", "kasir": "pos", "gudang": "inventori"}


def now() -> datetime:
    return datetime.now(TZ)


def rp(n) -> str:
    """Format rupiah: 253000 -> Rp253.000"""
    return "Rp" + f"{int(round(float(n))):,}".replace(",", ".")


def jt(n) -> str:
    return f"{float(n) / 1e6:.1f}".replace(".", ",") + " jt"
