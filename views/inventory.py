import streamlit as st

from selaras import bundles, ui
from selaras.store import get_store


def status(r):
    return "Habis" if r["stock"] <= 0 else ("Menipis" if r["stock"] <= r["min_stock"] else "Aman")


def render():
    store = get_store()
    ui.page_title("Inventori", "Stok barang toko")
    prods = store.read("products")
    prods["Status"] = prods.apply(status, axis=1)
    out, low = int((prods["Status"] == "Habis").sum()), int((prods["Status"] == "Menipis").sum())
    ui.stats([
        ("Jenis barang", len(prods), "box", ""),
        ("Menipis", low, "alert", ui.badge("Perlu restok" if low else "Aman", "warn" if low else "ok")),
        ("Habis", out, "alert", ui.badge("Tidak bisa dijual" if out else "Aman", "bad" if out else "ok")),
    ])

    bdf = bundles.build(store)
    risky = bdf[bdf["active"] & bdf["in_catalog"] & ((bdf["stock_a"] <= 15) | (bdf["stock_b"] <= 15))]
    if not risky.empty:
        tips_html = "".join(
            f"<p><b>{ui.esc(r['name_a'])}</b> dan <b>{ui.esc(r['name_b'])}</b> sering dibeli bersamaan. "
            f"Jaga stok keduanya agar penawaran di kasir tidak sia-sia (sekarang {int(r['stock_a'])} dan {int(r['stock_b'])}).</p>"
            for _, r in risky.head(4).iterrows()
        )
        st.markdown(
            f'<div class="sx-tip"><span class="overline">Saran dari pola belanja</span>{tips_html}</div>',
            unsafe_allow_html=True,
        )

    with ui.card():
        st.markdown("<h3 style='margin:0 0 12px'>Stok barang</h3>", unsafe_allow_html=True)
        a, b, c2 = st.columns([1.4, 1.8, 1.1], vertical_alignment="bottom")
        f = a.segmented_control("Tampilkan", ["Semua", "Menipis", "Habis"], default="Semua", key="inv_f", label_visibility="collapsed")
        q = b.text_input("Cari barang", placeholder="Cari barang", key="inv_q", label_visibility="collapsed", live=True)
        if c2.button("Tambah stok", icon=":material/add:", type="primary", use_container_width=True):
            add_stock()
        v = prods
        if f in ("Menipis", "Habis"):
            v = v[v["Status"] == f]
        if q:
            v = v[v["name"].str.contains(q, case=False, regex=False)]

        if v.empty:
            st.markdown("<p style='text-align:center;color:var(--ink3);padding:18px 0'>Tidak ada barang yang cocok.</p>", unsafe_allow_html=True)
        else:
            tone_map = {"Habis": "bad", "Menipis": "warn", "Aman": "ok"}
            rows_html = "".join(
                f"<tr><td><b>{ui.esc(r['name'])}</b></td>"
                f"<td class='muted'>{ui.esc(r['category'])}</td>"
                f"<td class='r'><b>{int(r['stock'])}</b></td>"
                f"<td class='r faint'>{int(r['min_stock'])}</td>"
                f"<td>{ui.badge(r['Status'], tone_map[r['Status']])}</td></tr>"
                for _, r in v.head(60).iterrows()
            )
            st.markdown(
                f'<div class="sx-scrollx" style="max-height:520px;overflow:auto">'
                f'<table class="sx-tbl"><thead><tr><th>Barang</th><th>Kategori</th>'
                f'<th class="r">Stok</th><th class="r">Minimum</th><th>Status</th></tr></thead>'
                f'<tbody>{rows_html}</tbody></table></div>',
                unsafe_allow_html=True,
            )
            if len(v) > 60:
                st.caption(f"Menampilkan 60 dari {len(v)} barang. Gunakan pencarian untuk menemukan barang lain.")

    with st.expander("Tambah barang baru"):
        with st.form("new_prod", clear_on_submit=True):
            n = st.text_input("Nama barang")
            cat = st.selectbox("Kategori", sorted(set(prods["category"]) | {"Dekorasi", "Dapur", "Tas", "Lainnya"}))
            price = st.number_input("Harga jual (Rp)", min_value=0, step=500)
            stock = st.number_input("Stok awal", min_value=0, step=1)
            mn = st.number_input("Batas minimum stok", min_value=0, value=15, step=1)
            if st.form_submit_button("Simpan barang", type="primary"):
                if not n.strip() or price <= 0:
                    st.error("Isi nama barang dan harga.")
                elif n.strip().upper() in set(prods["name"].str.upper()):
                    st.error("Nama barang sudah ada.")
                else:
                    store.append("products", dict(id=int(prods["id"].max()) + 1, name=n.strip(), category=cat, price=price, stock=stock, min_stock=mn))
                    st.toast("Barang ditambahkan")
                    st.rerun()
    with st.expander("Ubah harga atau batas minimum"):
        base = store.read("products")
        ed = st.data_editor(
            base[["id", "name", "category", "price", "min_stock"]],
            hide_index=True,
            use_container_width=True,
            key="inv_edit",
            disabled=["id", "name"],
            column_config={
                "id": None,
                "name": "Barang",
                "category": "Kategori",
                "price": st.column_config.NumberColumn("Harga (Rp)", min_value=0, step=500),
                "min_stock": st.column_config.NumberColumn("Minimum", min_value=0),
            },
        )
        if st.button("Simpan perubahan barang"):
            new = base.copy()
            for col in ("category", "price", "min_stock"):
                new[col] = ed[col].values
            store.write("products", new)
            st.toast("Perubahan disimpan")
            st.rerun()


@st.dialog("Tambah stok")
def add_stock():
    store = get_store()
    prods = store.read("products")
    pid = st.selectbox(
        "Barang",
        prods["id"],
        format_func=lambda i: f"{prods.set_index('id').loc[i, 'name']} (stok {prods.set_index('id').loc[i, 'stock']})",
    )
    qty = st.number_input("Jumlah masuk", min_value=1, value=20, step=1)
    if st.button("Simpan", type="primary", use_container_width=True):
        prods = prods.set_index("id")
        prods.loc[pid, "stock"] += int(qty)
        store.write("products", prods.reset_index())
        st.toast(f"Stok bertambah {int(qty)}")
        st.rerun()
