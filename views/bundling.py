import pandas as pd
import streamlit as st

from selaras import bundles, ui
from selaras.core import rp
from selaras.store import get_store


def render():
    store = get_store()
    ui.page_title("Rekomendasi bisnis", "Paket bundling dari pola belanja pelanggan")
    m = bundles.meta()
    df = bundles.build(store)
    n_on = int(df["active"].sum())
    with ui.card():
        st.markdown('<span class="overline">Hasil analisis keranjang belanja</span>', unsafe_allow_html=True)
        st.markdown(
            f"Dari **{m.get('n_baskets', 17901):,}** keranjang belanja ditemukan **{m.get('n_rules', 279)}** pola. "
            f"Pasangan barang yang paling sering dibeli bersamaan bisa dijadikan paket dengan harga khusus. "
            f"Paket yang aktif tampil paling atas di kasir.".replace(",", "."))
        st.markdown(ui.badge(f"{n_on} dari {len(df)} paket aktif di kasir", "pink"), unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1.3, 1.6, 1], vertical_alignment="bottom")
    flt = c1.segmented_control("Tampilkan", ["Semua", "Aktif", "Nonaktif"], default="Semua", key="b_flt")
    q = c2.text_input("Cari barang", placeholder="mis. teacup", key="b_q")
    tech = c3.toggle("Detail teknis", key="b_tech")

    v = df.copy()
    if flt == "Aktif":
        v = v[v["active"]]
    elif flt == "Nonaktif":
        v = v[~v["active"]]
    if q:
        v = v[v["name_a"].str.contains(q, case=False) | v["name_b"].str.contains(q, case=False)]

    v["Pembeli"] = v.apply(lambda r: f"{round(r['confidence'] * 10)} dari 10 pembeli {r['name_a']} juga membeli {r['name_b']}", axis=1)
    v["Barang A"], v["Barang B"] = v["name_a"], v["name_b"]
    v["Harga normal"], v["Harga paket"] = v["normal"], v["price"]
    v["Tersedia"] = v["available"]
    v["Status stok"] = v.apply(lambda r: "Barang belum ada di inventori" if not r["in_catalog"] else ("Tidak bisa dibeli, ada barang habis" if r["available"] == 0 else "Bisa dibeli"), axis=1)
    v["Aktif"], v["Diskon (%)"] = v["active"], v["discount"]
    cols = ["Aktif", "Barang A", "Barang B", "Pembeli", "Harga normal", "Diskon (%)", "Harga paket", "Tersedia", "Status stok"]
    if tech:
        v["Confidence (%)"] = (v["confidence"] * 100).round(0)
        v["Lift"] = v["lift"].round(1)
        cols += ["Confidence (%)", "Lift"]
    st.caption("Centang Aktif dan pilih diskon, lalu tekan Simpan. Harga paket dibulatkan ke Rp500.")
    edited = st.data_editor(
        v[cols + ["key"]], hide_index=True, use_container_width=True, height=min(620, 60 + 36 * len(v)), key="b_editor",
        disabled=[c for c in cols if c not in ("Aktif", "Diskon (%)")],
        column_config={
            "key": None,
            "Aktif": st.column_config.CheckboxColumn("Aktif", width="small"),
            "Diskon (%)": st.column_config.SelectboxColumn("Diskon (%)", options=[0, 5, 10, 15, 20], width="small"),
            "Harga normal": st.column_config.NumberColumn(format="Rp%d"),
            "Harga paket": st.column_config.NumberColumn("Harga paket (sebelum diskon baru)", format="Rp%d"),
            "Pembeli": st.column_config.TextColumn(width="large"),
        },
    )
    if st.button("Simpan perubahan", type="primary"):
        state = store.read("bundles").set_index("key")
        for _, r in edited.iterrows():
            state.loc[r["key"], ["active", "discount"]] = [bool(r["Aktif"]), int(r["Diskon (%)"])]
        store.write("bundles", state.reset_index())
        st.toast("Paket diperbarui")
        st.rerun()
    st.caption("Data pola berasal dari analisis Market Basket (FP-Growth, support 1,5%, confidence 50%, lift 3). Harga dan stok diambil dari halaman Inventori.")
