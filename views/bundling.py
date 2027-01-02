import streamlit as st

from selaras import bundles, ui
from selaras.core import rp
from selaras.store import get_store


def _save_rule(store, key: str, active: bool, discount: int):
    state = store.read("bundles").set_index("key")
    state.loc[key, ["active", "discount"]] = [bool(active), int(discount)]
    store.write("bundles", state.reset_index())


def _save_rule_from_widgets(key: str, active_key: str, discount_key: str, was_active: bool):
    active = bool(st.session_state[active_key])
    discount = int(st.session_state[discount_key])
    _save_rule(get_store(), key, active, discount)
    if active != was_active:
        st.toast("Paket tampil di kasir" if active else "Paket disembunyikan dari kasir")
    else:
        st.toast("Paket diperbarui")


def _render_card(store, r, idx: int):
    key = r["key"]
    avail = bool(r["in_catalog"] and r["available"] > 0)
    k = max(0, min(10, round(float(r["confidence"]) * 10)))
    conf_pct = round(float(r["confidence"]) * 100)
    lift_val = f"{float(r['lift']):.1f}".replace(".", ",")
    active_key = f"bt_{idx}_{key}"
    discount_key = f"bd_{idx}_{key}"

    status_badge = ""
    if not r["in_catalog"]:
        status_badge = ui.badge("Belum ada di inventori", "neutral")
    elif not avail:
        status_badge = ui.badge("Stok habis", "bad")

    with ui.card("rec"):
        top_l, top_r = st.columns([3.2, 1], vertical_alignment="center")
        top_l.markdown(
            f'<div style="display:flex;gap:6px;flex-wrap:wrap">'
            f'{ui.badge("Hasil analisis", "pink")}{status_badge}</div>',
            unsafe_allow_html=True,
        )
        top_r.toggle(
            "Aktif",
            value=bool(r["active"]),
            key=active_key,
            label_visibility="collapsed",
            on_change=_save_rule_from_widgets,
            args=(key, active_key, discount_key, bool(r["active"])),
        )

        st.markdown(
            f'<div class="pair">'
            f'<div class="pitem"><span class="mono">{ui.icon("cup", 17)}</span><span>{ui.esc(r["name_a"])}</span></div>'
            f'<div class="plus">{ui.icon("plus", 17)}</div>'
            f'<div class="pitem"><span class="mono">{ui.icon("box", 17)}</span><span>{ui.esc(r["name_b"])}</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        disc = int(r["discount"])
        if r["in_catalog"]:
            if disc:
                price_html = (
                    f'<div class="bprice-row">'
                    f'<div class="bprice-main"><span class="strike">{rp(r["normal"])}</span>'
                    f'<span class="disp num" style="font-size:1.4rem;font-weight:600">{rp(r["price"])}</span></div>'
                    f'{ui.badge(f"Hemat {rp(r["normal"] - r["price"])}", "ok")}</div>'
                )
            else:
                price_html = (
                    f'<div class="bprice-row">'
                    f'<div class="bprice-main"><span class="disp num" style="font-size:1.4rem;font-weight:600">{rp(r["normal"])}</span></div>'
                    f'{ui.badge("Tanpa diskon", "neutral")}</div>'
                )
        else:
            price_html = f'<div class="bprice-row"><div class="bprice-main">{ui.badge("Lengkapi stok & harga di Inventori", "neutral")}</div></div>'
        st.markdown(price_html, unsafe_allow_html=True)

        dl, dr = st.columns([1.2, 1], vertical_alignment="center")
        dl.markdown("<span style='font-weight:600;font-size:.88rem;color:var(--ink)'>Diskon paket</span>", unsafe_allow_html=True)
        opts = [0, 5, 10, 15, 20]
        cur_idx = opts.index(disc) if disc in opts else 2
        dr.selectbox(
            "Diskon paket",
            opts,
            index=cur_idx,
            format_func=lambda d: f"{d}%" if d else "Tanpa diskon",
            key=discount_key,
            label_visibility="collapsed",
            on_change=_save_rule_from_widgets,
            args=(key, active_key, discount_key, bool(r["active"])),
        )

        dots_html = "".join(f'<i class="{"f" if j < k else ""}"></i>' for j in range(10))
        st.markdown(
            f'<div class="dots" aria-hidden="true">{dots_html}</div>'
            f'<p class="rec-desc">'
            f'<b>{k} dari 10</b> pembeli {ui.esc(r["name_a"])} juga membeli {ui.esc(r["name_b"])}.</p>',
            unsafe_allow_html=True,
        )

        with st.expander("Detail teknis"):
            st.markdown(
                f'<div style="display:grid;grid-template-columns:auto 1fr;gap:4px 16px;font-size:.85rem">'
                f'<span style="color:var(--ink2)">Confidence</span><b>{conf_pct}%</b>'
                f'<span style="color:var(--ink2)">Lift</span><b>{lift_val}</b>'
                f'</div>'
                f'<p style="color:var(--ink3);font-size:.82rem;margin:8px 0 0">'
                f'Lift {lift_val} berarti pasangan ini dibeli bersama {lift_val} kali lebih sering dari kebetulan.</p>',
                unsafe_allow_html=True,
            )


def render():
    store = get_store()
    ui.page_title("Rekomendasi bisnis", "Paket bundling dari pola belanja pelanggan")
    m = bundles.meta()
    df = bundles.build(store)
    n_on = int(df["active"].sum())
    n_total = len(df)

    with ui.card():
        st.markdown(
            f'<p class="overline" style="margin:0">Hasil analisis keranjang belanja</p>'
            f'<h2 class="disp" style="font-size:1.5rem!important;margin:6px 0 8px!important">Paket bundling dari pola pelanggan</h2>'
            f'<p style="color:var(--ink2);max-width:66ch;margin:0 0 14px;font-size:.94rem">'
            f'Dari <b>{m.get("n_baskets", 17901):,}</b> keranjang belanja ditemukan <b>{m.get("n_rules", 279)}</b> pola. '
            f'Pasangan barang yang paling sering dibeli bersamaan bisa dijadikan paket dengan harga khusus. '
            f'Paket yang aktif tampil paling atas di kasir.</p>'.replace(",", "."),
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns([1.3, 1.8, 1.4], vertical_alignment="center")
        c1.markdown(ui.badge(f"{n_on} dari {n_total} paket aktif di kasir", "pink"), unsafe_allow_html=True)
        flt = c2.segmented_control(
            "Filter",
            [f"Semua ({n_total})", "Aktif", "Nonaktif"],
            default=f"Semua ({n_total})",
            label_visibility="collapsed",
            key="b_flt",
        ) or f"Semua ({n_total})"
        q = c3.text_input("Cari", placeholder="Cari barang, mis. teacup", label_visibility="collapsed", key="b_q", live=True)

    v = df.copy()
    if flt == "Aktif":
        v = v[v["active"]]
    elif flt == "Nonaktif":
        v = v[~v["active"]]
    if q:
        v = v[v["name_a"].str.contains(q, case=False, regex=False) | v["name_b"].str.contains(q, case=False, regex=False)]

    if v.empty:
        with ui.card():
            st.markdown("<p style='text-align:center;color:var(--ink3);margin:12px 0'>Tidak ada paket pada filter ini.</p>", unsafe_allow_html=True)
        return

    limit = st.session_state.setdefault("b_limit", 12)
    shown = v.head(limit)
    records = list(shown.iterrows())
    for row_start in range(0, len(records), 3):
        cols = st.columns(3, gap="medium")
        for col_idx, (_, r) in enumerate(records[row_start : row_start + 3]):
            with cols[col_idx]:
                _render_card(store, r, row_start + col_idx)

    if len(v) > limit:
        c = st.columns([1, 1.2, 1])[1]
        if c.button(f"Tampilkan lebih banyak ({len(v) - limit})", use_container_width=True):
            st.session_state["b_limit"] = limit + 12
            st.rerun()

    st.caption("Data pola berasal dari analisis Market Basket (FP-Growth, support 1,5%, confidence 50%, lift 3). Harga dan stok diambil dari halaman Inventori.")
