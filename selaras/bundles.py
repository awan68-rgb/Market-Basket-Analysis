"""Paket bundling dari hasil analisis MBA (data/mba_rules.joblib).

Aturan A -> B dengan satu barang di tiap sisi diubah menjadi pasangan tanpa urutan {A, B}.
Bila ada dua arah, dipakai arah dengan confidence tertinggi. Status aktif dan diskon disimpan di tabel `bundles`.
"""
from __future__ import annotations

import joblib
import pandas as pd
import streamlit as st

from .store import ROOT, BaseStore

RULES_FILE = ROOT / "data" / "mba_rules.joblib"


@st.cache_data(show_spinner=False)
def load_pairs() -> pd.DataFrame:
    obj = joblib.load(RULES_FILE)
    rules = obj["rules"] if isinstance(obj, dict) else obj
    rows = []
    for _, r in rules.iterrows():
        a, c = set(r["antecedents"]), set(r["consequents"])
        if len(a) == 1 and len(c) == 1:
            x, y = next(iter(a)), next(iter(c))
            rows.append(dict(key="|".join(sorted([x, y])), a=x, b=y, confidence=float(r["confidence"]),
                             lift=float(r["lift"]), support=float(r["support"])))
    df = pd.DataFrame(rows)
    df = df.sort_values("confidence", ascending=False).drop_duplicates("key").reset_index(drop=True)
    return df


def meta() -> dict:
    obj = joblib.load(RULES_FILE)
    return obj.get("metadata", {}) if isinstance(obj, dict) else {}


def build(store: BaseStore) -> pd.DataFrame:
    """Gabungkan pasangan MBA + status aktif/diskon + harga dan stok barang saat ini."""
    pairs = load_pairs()
    state = store.read("bundles").set_index("key")
    prods = store.read("products")
    idx = {n.upper(): r for n, r in zip(prods["name"], prods.to_dict("records"))}
    out = []
    for p in pairs.to_dict("records"):
        pa, pb = idx.get(p["a"].upper()), idx.get(p["b"].upper())
        st_ = state.loc[p["key"]] if p["key"] in state.index else None
        disc = int(st_["discount"]) if st_ is not None else 10
        row = dict(p)
        row.update(
            active=bool(st_["active"]) if st_ is not None else False,
            discount=disc,
            in_catalog=bool(pa and pb),
            name_a=pa["name"] if pa else p["a"].title(),
            name_b=pb["name"] if pb else p["b"].title(),
            id_a=int(pa["id"]) if pa else None,
            id_b=int(pb["id"]) if pb else None,
            price_a=int(pa["price"]) if pa else 0,
            price_b=int(pb["price"]) if pb else 0,
            stock_a=int(pa["stock"]) if pa else 0,
            stock_b=int(pb["stock"]) if pb else 0,
        )
        row["normal"] = row["price_a"] + row["price_b"]
        row["price"] = int(round(row["normal"] * (100 - disc) / 100 / 500) * 500)
        row["available"] = min(row["stock_a"], row["stock_b"]) if row["in_catalog"] else 0
        out.append(row)
    return pd.DataFrame(out)
