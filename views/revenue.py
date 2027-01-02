import altair as alt
import streamlit as st

from selaras import ui
from selaras.core import jt, now, rp
from selaras.store import get_store
from views.dashboard import daily, load_tx


def render():
    store = get_store()
    ui.page_title("Pendapatan", "Rincian penjualan per hari dan cara bayar")
    df = load_tx(store)
    if df.empty:
        st.info("Belum ada transaksi.")
        return

    per_label = st.segmented_control("Periode", ["7 hari", "14 hari", "30 hari"], default="7 hari", key="rev_per") or "7 hari"
    days = {"7 hari": 7, "14 hari": 14, "30 hari": 30}[per_label]
    g = daily(df, days)
    ui.stats([
        (f"Total {days} hari", jt(g["Total"].sum()), "chart", ""),
        ("Tunai", jt(g["Tunai"].sum()), "cash", ""),
        ("QRIS", jt(g["QRIS"].sum()), "receipt", ""),
        ("Transaksi", int(g["Transaksi"].sum()), "bag", ""),
    ])

    pal = ui.palette()
    with ui.card():
        st.markdown(
            f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px'>"
            f"<h3 style='margin:0'>Pendapatan per hari</h3>"
            f"<div class='sx-legend' style='margin:0'>"
            f"<span><i style='background:{pal['primary']}'></i>Tunai</span>"
            f"<span><i style='background:{pal['chart2']}'></i>QRIS</span></div></div>",
            unsafe_allow_html=True,
        )
        d = g.reset_index(names="Tanggal").melt(id_vars="Tanggal", value_vars=["Tunai", "QRIS"], var_name="Cara", value_name="Rp")
        d["Hari"] = d["Tanggal"].dt.strftime("%d %b")
        hari_order = d["Hari"].drop_duplicates().tolist()
        ch = (
            alt.Chart(d)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
            .encode(
                x=alt.X(
                    "Hari:N",
                    sort=hari_order,
                    title=None,
                    axis=alt.Axis(
                        labelAngle=-45 if days > 7 else 0,
                        labelOverlap=True,
                    ),
                ),
                y=alt.Y("Rp:Q", title="Rupiah", stack="zero"),
                color=alt.Color(
                    "Cara:N",
                    scale=alt.Scale(domain=["Tunai", "QRIS"], range=[pal["primary"], pal["chart2"]]),
                    legend=None,
                ),
                tooltip=["Hari", "Cara", alt.Tooltip("Rp:Q", format=",.0f")],
            )
            .properties(height=290)
        )
        st.altair_chart(ui.style_chart(ch), use_container_width=True, theme=None)

    with ui.card():
        st.markdown("<h3 style='margin:0 0 10px'>Rincian</h3>", unsafe_allow_html=True)
        t = g.reset_index(names="Tanggal").sort_values("Tanggal", ascending=False)
        today_date = now().date()
        body = ""
        for _, row in t.iterrows():
            is_today = row["Tanggal"].date() == today_date
            badge = f' {ui.badge("Hari ini", "pink")}' if is_today else ""
            hari = row["Tanggal"].strftime("%a, %d %b %Y")
            if int(row["Transaksi"]) == 0:
                body += f'<tr><td><b>{ui.esc(hari)}</b>{badge}</td><td colspan="4" class="faint">Tidak ada transaksi</td></tr>'
            else:
                body += (
                    f'<tr><td><b>{ui.esc(hari)}</b>{badge}</td>'
                    f'<td class="r">{rp(row["Tunai"])}</td>'
                    f'<td class="r">{rp(row["QRIS"])}</td>'
                    f'<td class="r"><b>{rp(row["Total"])}</b></td>'
                    f'<td class="r">{int(row["Transaksi"])}</td></tr>'
                )
        st.markdown(
            f'<div class="sx-scrollx"><table class="sx-tbl">'
            f'<thead><tr><th>Hari</th><th class="r">Tunai</th><th class="r">QRIS</th>'
            f'<th class="r">Total</th><th class="r">Transaksi</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>',
            unsafe_allow_html=True,
        )
