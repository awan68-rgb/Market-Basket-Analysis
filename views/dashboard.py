import json

import altair as alt
import pandas as pd
import streamlit as st

from selaras import ui
from selaras.core import jt, now, rp
from selaras.store import get_store

GREEN, PINK, SAGE = "#1C4630", "#FF2E88", "#8DB89D"


def load_tx(store) -> pd.DataFrame:
    df = store.read("transactions")
    if df.empty:
        return df.assign(date=pd.Series(dtype="object"))
    df["ts"] = pd.to_datetime(df["ts"], utc=True, format="ISO8601").dt.tz_convert("Asia/Jakarta")
    df["date"] = df["ts"].dt.date
    return df


def units_by_product(df: pd.DataFrame) -> pd.Series:
    cnt: dict[str, int] = {}
    for raw in df["items"]:
        for it in json.loads(raw or "[]"):
            for m in it.get("members", [it["name"]]):
                cnt[m] = cnt.get(m, 0) + int(it["qty"])
    return pd.Series(cnt, dtype=int).sort_values(ascending=False)


def daily(df: pd.DataFrame, days: int) -> pd.DataFrame:
    end = now().date()
    idx = pd.date_range(end - pd.Timedelta(days=days - 1), end).date
    g = df.groupby(["date", "method"])["total"].sum().unstack(fill_value=0).reindex(idx, fill_value=0)
    for c in ("Tunai", "QRIS"):
        if c not in g:
            g[c] = 0
    g["Total"] = g["Tunai"] + g["QRIS"]
    g["Transaksi"] = df.groupby("date").size().reindex(idx, fill_value=0)
    g.index = pd.to_datetime(g.index)
    return g


def bar_total(g: pd.DataFrame, weekly: bool = False):
    d = g.reset_index(names="Tanggal")
    if weekly:
        d = d.set_index("Tanggal").resample("W-SUN")[["Tunai", "QRIS", "Total"]].sum().reset_index()
        d["Label"] = d["Tanggal"].dt.strftime("%d %b")
    else:
        d["Label"] = d["Tanggal"].dt.strftime("%a %d")
    d["Hari ini"] = d["Tanggal"].dt.date == now().date() if not weekly else d.index == len(d) - 1
    d["Juta"] = d["Total"] / 1e6
    return (alt.Chart(d).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)
            .encode(x=alt.X("Label:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
                    y=alt.Y("Juta:Q", title="Juta rupiah"),
                    color=alt.condition("datum['Hari ini']", alt.value(PINK), alt.value(GREEN)),
                    tooltip=[alt.Tooltip("Label:N", title="Periode"), alt.Tooltip("Total:Q", title="Total", format=",.0f")])
            .properties(height=280))


def render():
    store = get_store()
    ui.page_title("Dashboard", "Ringkasan penjualan toko")
    df = load_tx(store)
    prods = store.read("products")
    if df.empty:
        st.info("Belum ada transaksi. Data akan muncul setelah kasir menyelesaikan penjualan pertama.")
        return
    today = df[df["date"] == now().date()]
    avg = today["total"].mean() if len(today) else 0
    low = int((prods["stock"] <= prods["min_stock"]).sum())
    ui.stats([
        ("Pendapatan hari ini", rp(today["total"].sum()), "cash", ui.badge("Hari ini", "ok")),
        ("Transaksi", len(today), "receipt", ui.badge("Hari ini", "neutral")),
        ("Rata-rata belanja", rp(avg), "bag", ui.badge("Per transaksi", "neutral")),
        ("Stok menipis", low, "alert", ui.badge("Perlu restok" if low else "Aman", "warn" if low else "ok")),
    ])

    left, right = st.columns([1.7, 1])
    with left, ui.card():
        a, b = st.columns([1, 1], vertical_alignment="center")
        a.subheader("Pendapatan")
        per = b.segmented_control("Periode", ["7 hari", "4 minggu"], default="7 hari", label_visibility="collapsed", key="dash_per")
        if per == "4 minggu":
            st.altair_chart(ui.style_chart(bar_total(daily(df, 28), weekly=True)), use_container_width=True, theme=None)
        else:
            st.altair_chart(ui.style_chart(bar_total(daily(df, 7))), use_container_width=True, theme=None)
    with right, ui.card():
        st.subheader("Cara bayar")
        w = df[df["date"] >= (now().date() - pd.Timedelta(days=6))]
        by = w.groupby("method")["total"].sum().reindex(["Tunai", "QRIS"], fill_value=0).reset_index()
        by.columns = ["Cara", "Total"]
        by["Persen"] = by["Total"] / max(by["Total"].sum(), 1)
        ch = (alt.Chart(by).mark_arc(innerRadius=62, outerRadius=100)
              .encode(theta="Total:Q", color=alt.Color("Cara:N", scale=alt.Scale(domain=["Tunai", "QRIS"], range=[GREEN, PINK]), legend=alt.Legend(orient="bottom", title=None)),
                      tooltip=["Cara", alt.Tooltip("Total:Q", format=",.0f")]).properties(height=260))
        st.altair_chart(ui.style_chart(ch), use_container_width=True, theme=None)
        st.caption(f"Total 7 hari: {jt(by['Total'].sum())}")

    l2, r2 = st.columns(2)
    with l2, ui.card():
        st.subheader("Produk terlaris")
        top = units_by_product(w).head(6)
        if top.empty:
            st.caption("Belum ada penjualan 7 hari terakhir.")
        else:
            st.dataframe(top.rename("Unit terjual").rename_axis("Produk").reset_index(), hide_index=True, use_container_width=True,
                         column_config={"Unit terjual": st.column_config.ProgressColumn("Unit terjual", min_value=0, max_value=int(top.max()), format="%d")})
    with r2, ui.card():
        st.subheader("Transaksi terakhir")
        rec = df.sort_values("ts", ascending=False).head(6).copy()
        rec["Waktu"] = rec["ts"].dt.strftime("%d %b %H.%M")
        rec["Barang"] = rec["items"].map(lambda s: sum(i["qty"] for i in json.loads(s or "[]")))
        rec["Total"] = rec["total"].map(rp)
        st.dataframe(rec[["Waktu", "method", "Barang", "Total"]].rename(columns={"method": "Cara bayar"}), hide_index=True, use_container_width=True)
    with ui.card():
        a, b = st.columns([3, 1], vertical_alignment="center")
        a.markdown("**Saran dari pola belanja pelanggan**  \nJadikan pasangan barang yang sering dibeli bersamaan sebagai paket bundling. Paket aktif tampil paling atas di kasir.")
        pg = st.session_state.get("_pages", {}).get("bundling")
        if pg:
            b.page_link(pg, label="Lihat rekomendasi", icon=":material/arrow_forward:", use_container_width=True)