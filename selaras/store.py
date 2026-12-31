"""Penyimpanan data. Satu antarmuka, dua tempat penyimpanan:

- SheetsStore : Google Sheets (dipakai saat secrets `gsheets` tersedia; tahan restart di Community Cloud)
- LocalStore  : file CSV di data/local (untuk pengembangan lokal)

Setiap tabel adalah satu worksheet/file dengan kolom tetap (lihat SCHEMAS).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from .security import hash_password

ROOT = Path(__file__).resolve().parent.parent

SCHEMAS = {
    "users": ["email", "username", "name", "role", "active", "pw_hash"],
    "pending": ["email", "requested_at"],
    "products": ["id", "name", "category", "price", "stock", "min_stock"],
    "bundles": ["key", "active", "discount"],
    "transactions": ["id", "ts", "cashier", "method", "subtotal", "tax", "total", "cash", "items"],
}
INT_COLS = {  # kolom angka per tabel (id transaksi adalah teks, id produk adalah angka)
    "products": {"id", "price", "stock", "min_stock"},
    "bundles": {"discount"},
    "transactions": {"subtotal", "tax", "total", "cash"},
}
BOOL_COLS = {"active"}


def _coerce(name: str, df: pd.DataFrame) -> pd.DataFrame:
    cols = SCHEMAS[name]
    for c in cols:
        if c not in df.columns:
            df[c] = ""
    df = df[cols].copy()
    for c in cols:
        if c in INT_COLS.get(name, ()):
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
        elif c in BOOL_COLS:
            df[c] = df[c].map(lambda v: str(v).strip().lower() in ("true", "1", "yes", "ya"))
        else:
            df[c] = df[c].fillna("").astype(str)
    return df.reset_index(drop=True)


class BaseStore:
    kind = "base"

    def _load(self, name: str) -> pd.DataFrame | None:  # pragma: no cover
        raise NotImplementedError

    def _save(self, name: str, df: pd.DataFrame) -> None:  # pragma: no cover
        raise NotImplementedError

    def read(self, name: str) -> pd.DataFrame:
        raw = self._load(name)
        return _coerce(name, raw if raw is not None else pd.DataFrame(columns=SCHEMAS[name]))

    def write(self, name: str, df: pd.DataFrame) -> None:
        self._save(name, _coerce(name, df))

    def append(self, name: str, row: dict) -> None:
        df = self.read(name)
        self.write(name, pd.concat([df, pd.DataFrame([row])], ignore_index=True))

    # ---- isi awal ----
    def ensure_seed(self) -> None:
        if self._load("users") is None or self.read("users").empty:
            self.write("users", pd.DataFrame([
                dict(email="rina.admin@selaras.id", username="admin", name="Rina Wulandari", role="admin", active=True, pw_hash=hash_password("admin123")),
                dict(email="dewi.kasir@gmail.com", username="kasir", name="Dewi Anggraini", role="kasir", active=True, pw_hash=hash_password("kasir123")),
                dict(email="bagas.gudang@gmail.com", username="gudang", name="Bagas Pratama", role="gudang", active=True, pw_hash=hash_password("gudang123")),
            ]))
        if self._load("products") is None or self.read("products").empty:
            self.write("products", pd.read_csv(ROOT / "data" / "seed_products.csv"))
        for t in ("pending", "bundles", "transactions"):
            if self._load(t) is None:
                self.write(t, pd.DataFrame(columns=SCHEMAS[t]))
        if self.read("bundles").empty:  # awal: 8 paket dengan confidence tertinggi diaktifkan (diskon 10%)
            from .bundles import build

            b = build(self)
            top = b[b["in_catalog"]].sort_values("confidence", ascending=False).head(8)
            self.write("bundles", pd.DataFrame({"key": top["key"], "active": True, "discount": 10}))
        if self.read("transactions").empty:
            self.write("transactions", demo_transactions(self.read("products")))


def demo_transactions(products: pd.DataFrame, days: int = 14, seed: int = 42) -> pd.DataFrame:
    """Riwayat transaksi CONTOH agar dashboard tidak kosong saat pertama dijalankan."""
    from .core import PPN, now

    rng = np.random.default_rng(seed)
    base = now().replace(hour=0, minute=0, second=0, microsecond=0)
    rows, n = [], 1
    for d in range(days, -1, -1):
        day = base - pd.Timedelta(days=d)
        for _ in range(int(rng.integers(18, 40)) if d else int(rng.integers(8, 16))):
                        if d == 0:  # hari ini: sebar sepanjang waktu yang sudah lewat
                ts = day + pd.Timedelta(minutes=int(rng.integers(0, max(2, int((now() - day).total_seconds() // 60)))))
            else:
                ts = day + pd.Timedelta(hours=int(rng.integers(9, 18)), minutes=int(rng.integers(0, 60)))
            if ts > now():
                continue
            pick = products.sample(int(rng.integers(1, 5)), random_state=int(rng.integers(0, 10**6)))
            items, sub = [], 0
            for _, p in pick.iterrows():
                q = int(rng.integers(1, 4))
                items.append({"type": "p", "name": p["name"], "qty": q, "value": int(p["price"]) * q, "members": [p["name"]]})
                sub += int(p["price"]) * q
            tax = round(sub * PPN)
            method = "QRIS" if rng.random() < 0.43 else "Tunai"
            rows.append(dict(id=f"DEMO-{n:04d}", ts=ts.isoformat(), cashier="demo", method=method, subtotal=sub, tax=tax,
                             total=sub + tax, cash=sub + tax, items=json.dumps(items)))
            n += 1
    return pd.DataFrame(rows)


class LocalStore(BaseStore):
    kind = "lokal (CSV)"

    def __init__(self, folder: Path):
        self.dir = Path(folder)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _load(self, name):
        f = self.dir / f"{name}.csv"
        return pd.read_csv(f, dtype=str, keep_default_na=False) if f.exists() else None

    def _save(self, name, df):
        df.to_csv(self.dir / f"{name}.csv", index=False)


class SheetsStore(BaseStore):
    kind = "Google Sheets"
    TTL = 8  # detik; menghemat kuota API

    def __init__(self, spreadsheet_id: str, creds: dict):
        import gspread
        from google.oauth2.service_account import Credentials

        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        self.gc = gspread.authorize(Credentials.from_service_account_info(dict(creds), scopes=scopes))
        self.sh = self.gc.open_by_key(spreadsheet_id)
        self._cache: dict[str, tuple[float, pd.DataFrame | None]] = {}

    def _ws(self, name, create=False):
        import gspread

        try:
            return self.sh.worksheet(name)
        except gspread.WorksheetNotFound:
            if not create:
                return None
            return self.sh.add_worksheet(title=name, rows=200, cols=max(10, len(SCHEMAS[name])))

    def _load(self, name):
        hit = self._cache.get(name)
        if hit and time.time() - hit[0] < self.TTL:
            return None if hit[1] is None else hit[1].copy()
        ws = self._ws(name)
        df = None if ws is None else pd.DataFrame(ws.get_all_records(expected_headers=[]) or [], dtype=object)
        if ws is not None and df.empty:
            df = pd.DataFrame(columns=SCHEMAS[name])
        self._cache[name] = (time.time(), df)
        return None if df is None else df.copy()

    def _save(self, name, df):
        ws = self._ws(name, create=True)
        ws.clear()
        values = [list(df.columns)] + df.astype(object).where(df.notna(), "").values.tolist()
        ws.update(values, value_input_option="RAW")
        self._cache[name] = (time.time(), df.copy())


@st.cache_resource(show_spinner=False)
def get_store() -> BaseStore:
    try:
        if "gsheets" in st.secrets and "gcp_service_account" in st.secrets:
            s = SheetsStore(st.secrets["gsheets"]["spreadsheet"], st.secrets["gcp_service_account"])
        else:
            s = LocalStore(ROOT / "data" / "local")
    except FileNotFoundError:  # tidak ada secrets.toml sama sekali
        s = LocalStore(ROOT / "data" / "local")
    s.ensure_seed()
    return s
