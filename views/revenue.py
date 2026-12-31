import pandas as pd
import altair as alt
import streamlit as st

from selaras import ui
from selaras.core import jt, rp
from selaras.store import get_store
from views.dashboard import daily, load_tx


def render():
    store = get_store()
    ui.page_title("Pendapatan", "Rincian penjualan per hari dan cara bayar")
    df = load_tx(store)
    if df.empty:
        st.info("Belum ada transaksi.")
        return
    days = {"7 hari": 7, "14 hari": 14, "30 hari": 30}[st.segmented_control("Periode", ["7 hari", "14 hari", "30 hari"], default="7 hari", key="rev_per")]
    g = daily(df, days)
    ui.stats([
        (f"Total {days} hari", jt(g["Total"].sum()), "chart", ""),
        ("Tunai", jt(g["Tunai"].sum()), "cash", ""),
        ("QRIS", jt(g["QRIS"].sum()), "receipt", ""),
        ("Transaksi", int(g["Transaksi"].sum()), "bag", ""),
    ])
    with ui.card():
        d = g.reset_index(names="Tanggal").melt(id_vars="Tanggal", value_vars=["Tunai", "QRIS"], var_name="Cara", value_name="Rp")
        d["Hari"] = d["Tanggal"].dt.strftime("%d %b")
        ch = (alt.Chart(d).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
              .encode(x=alt.X("Hari:N", sort=None, title=None, axis=alt.Axis(labelAngle=-45 if days > 7 else 0)), y=alt.Y("Rp:Q", title="Rupiah", stack="zero"),
                      color=alt.Color("Cara:N", scale=alt.Scale(domain=["Tunai", "QRIS"], range=["#1C4630", "#8DB89D"]), legend=alt.Legend(orient="top", title=None)),
                      tooltip=["Hari", "Cara", alt.Tooltip("Rp:Q", format=",.0f")]).properties(height=300))
        st.altair_chart(ui.style_chart(ch), use_container_width=True, theme=None)
    with ui.card():
        st.subheader("Rincian")
        t = g.reset_index(names="Tanggal").sort_values("Tanggal", ascending=False)
        t["Hari"] = t["Tanggal"].dt.strftime("%a, %d %b %Y")
        for col in ("Tunai", "QRIS", "Total"):
            t[col] = t[col].map(rp)
        st.dataframe(t[["Hari", "Tunai", "QRIS", "Total", "Transaksi"]], hide_index=True, use_container_width=True)