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
    pal = ui.palette()
    d = g.reset_index(names="Tanggal")
    if weekly:
        d = d.set_index("Tanggal").resample("W-SUN")[["Tunai", "QRIS", "Total"]].sum().reset_index()
        d["Label"] = d["Tanggal"].dt.strftime("%d %b")
    else:
        d["Label"] = d["Tanggal"].dt.strftime("%a %d")
    d["Hari ini"] = d["Tanggal"].dt.date == now().date() if not weekly else d.index == len(d) - 1
    d["Juta"] = d["Total"] / 1e6
    return (
        alt.Chart(d)
        .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)
        .encode(
            x=alt.X("Label:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Juta:Q", title="Juta rupiah"),
            color=alt.condition("datum['Hari ini']", alt.value(pal["pink"]), alt.value(pal["primary"])),
            tooltip=[
                alt.Tooltip("Label:N", title="Periode"),
                alt.Tooltip("Total:Q", title="Total", format=",.0f"),
            ],
        )
        .properties(height=270)
    )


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

    left, right = st.columns([1.7, 1], gap="medium")
    with left, ui.card("chart-l"):
        a, b = st.columns([1, 1], vertical_alignment="center")
        a.subheader("Pendapatan")
        per = b.segmented_control("Periode", ["7 hari", "4 minggu"], default="7 hari", label_visibility="collapsed", key="dash_per")
        if per == "4 minggu":
            st.altair_chart(ui.style_chart(bar_total(daily(df, 28), weekly=True)), use_container_width=True, theme=None)
        else:
            st.altair_chart(ui.style_chart(bar_total(daily(df, 7))), use_container_width=True, theme=None)

    w = df[df["date"] >= (now().date() - pd.Timedelta(days=6))]
    with right, ui.card("chart-r"):
        st.subheader("Cara bayar")
        by = w.groupby("method")["total"].sum().reindex(["Tunai", "QRIS"], fill_value=0)
        tot_w = float(by.sum())
        pct_tunai = round(float(by["Tunai"]) / tot_w * 100) if tot_w > 0 else 50
        st.markdown(ui.donut_svg(pct_tunai, jt(tot_w), "7 hari"), unsafe_allow_html=True)

    l2, r2 = st.columns(2, gap="medium")
    with l2, ui.card("dash-b1"):
        st.markdown(
            "<div style='display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px'>"
            "<h3 style='margin:0'>Produk terlaris</h3>"
            "<span style='font-size:12px;color:var(--ink3)'>Unit terjual, 7 hari</span></div>",
            unsafe_allow_html=True,
        )
        top = units_by_product(w).head(5)
        if top.empty:
            st.caption("Belum ada penjualan 7 hari terakhir.")
        else:
            mxs = max(int(top.max()), 1)
            rows_html = "".join(
                f'<div class="sx-row">'
                f'<div class="grow"><div class="t">{ui.esc(name)}</div>'
                f'<div class="sx-hbar"><i style="width:{round(int(qty) / mxs * 100)}%"></i></div></div>'
                f'<b class="num">{int(qty)}</b></div>'
                for name, qty in top.items()
            )
            st.markdown(f'<div class="sx-list">{rows_html}</div>', unsafe_allow_html=True)

    with r2, ui.card("dash-b2"):
        st.markdown("<h3 style='margin:0 0 10px'>Transaksi terakhir</h3>", unsafe_allow_html=True)
        rec = df.sort_values("ts", ascending=False).head(5)
        rows_html = ""
        for _, row in rec.iterrows():
            n_items = sum(int(i["qty"]) for i in json.loads(row["items"] or "[]"))
            tone = "pink" if row["method"] == "QRIS" else "neutral"
            rows_html += (
                f'<div class="sx-row">'
                f'<span class="badge {tone}" style="min-width:58px;justify-content:center">{ui.esc(row["method"])}</span>'
                f'<div class="grow"><div class="t num">{rp(row["total"])}</div>'
                f'<div class="s">{n_items} barang, {row["ts"]:%d %b %H.%M}</div></div></div>'
            )
        st.markdown(f'<div class="sx-list">{rows_html}</div>', unsafe_allow_html=True)

    with ui.card("cta"):
        a, b = st.columns([3, 1], vertical_alignment="center")
        with a:
            st.markdown(
                "<div class='cta-title'>Saran dari pola belanja pelanggan</div>"
                "<p class='cta-sub'>Ada pasangan barang yang sering dibeli bersamaan. Jadikan paket bundling agar tampil paling atas di kasir.</p>",
                unsafe_allow_html=True,
            )
        pg = st.session_state.get("_pages", {}).get("bundling")
        if pg:
            with b:
                st.page_link(pg, label="Lihat rekomendasi", icon=":material/arrow_forward:", use_container_width=True)
