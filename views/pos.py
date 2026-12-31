import json
import uuid

import pandas as pd
import segno
import streamlit as st

from selaras import auth, bundles, ui
from selaras.core import PPN, now, rp
from selaras.store import get_store


# ---------- keranjang ----------
def _cart():
    return st.session_state.setdefault("cart", [])


def used(pid: int) -> int:
    """Jumlah unit barang ini yang sudah dipakai di keranjang (satuan + dalam paket)."""
    bdf = st.session_state.get("_bdf")
    n = 0
    for c in _cart():
        if c["t"] == "p" and c["id"] == pid:
            n += c["q"]
        elif c["t"] == "b":
            r = bdf[bdf["key"] == c["key"]].iloc[0]
            if pid in (r["id_a"], r["id_b"]):
                n += c["q"]
    return n


def add_product(pid: int):
    p = st.session_state["_prods"].set_index("id").loc[pid]
    if used(pid) >= int(p["stock"]):
        st.toast(f"Stok tersisa {int(p['stock'])}")
        return
    for c in _cart():
        if c["t"] == "p" and c["id"] == pid:
            c["q"] += 1
            return
    _cart().append({"t": "p", "id": pid, "q": 1})


def add_bundle(key: str):
    r = st.session_state["_bdf"].set_index("key").loc[key]
    if not r["in_catalog"] or used(int(r["id_a"])) >= r["stock_a"] or used(int(r["id_b"])) >= r["stock_b"]:
        st.toast("Stok paket tidak cukup")
        return
    for c in _cart():
        if c["t"] == "b" and c["key"] == key:
            c["q"] += 1
            return
    _cart().append({"t": "b", "key": key, "q": 1})
    st.toast("Paket ditambahkan")


def change_qty(i: int, delta: int):
    c = _cart()[i]
    if delta > 0:
        (add_product(c["id"]) if c["t"] == "p" else add_bundle(c["key"]))
        return
    c["q"] += delta
    if c["q"] < 1:
        _cart().pop(i)


def remove_line(i: int):
    _cart().pop(i)


def lines():
    """Keranjang -> daftar baris lengkap dengan nama, harga, dan anggota paket."""
    prods = st.session_state["_prods"].set_index("id")
    bdf = st.session_state["_bdf"].set_index("key")
    out = []
    for i, c in enumerate(_cart()):
        if c["t"] == "p":
            p = prods.loc[c["id"]]
            out.append(dict(i=i, t="p", name=p["name"], unit=int(p["price"]), normal=int(p["price"]), q=c["q"], members=[c["id"]]))
        else:
            r = bdf.loc[c["key"]]
            out.append(dict(i=i, t="b", name=f"Paket: {r['name_a']} + {r['name_b']}", unit=int(r["price"]), normal=int(r["normal"]), q=c["q"],
                            members=[int(r["id_a"]), int(r["id_b"])]))
    return out


def totals(ls):
    sub = sum(l["unit"] * l["q"] for l in ls)
    save = sum((l["normal"] - l["unit"]) * l["q"] for l in ls)
    tax = round(sub * PPN)
    return dict(sub=sub, save=save, tax=tax, total=sub + tax, n=sum(l["q"] for l in ls))


# ---------- pembayaran ----------
@st.dialog("Pembayaran")
def checkout():
    store = get_store()
    ls = lines()
    t = totals(ls)
    if not ls:
        st.rerun()
    txid = st.session_state.setdefault("txid", "SLR-" + uuid.uuid4().hex[:8].upper())
    st.caption("Total tagihan")
    st.markdown(f"<div class='price' style='font-size:2.4rem'>{rp(t['total'])}</div>", unsafe_allow_html=True)
    method = st.segmented_control("Cara bayar", ["Tunai", "QRIS"], default="Tunai", key="pay_method", label_visibility="collapsed") or "Tunai"
    cash, ready = t["total"], False
    if method == "Tunai":
        sugg = [t["total"]]
        for step in (50000, 100000):
            v = -(-t["total"] // step) * step
            if v not in sugg:
                sugg.append(v)
        cols = st.columns(len(sugg))
        for c, v in zip(cols, sugg):
            c.button("Uang pas" if v == t["total"] else rp(v), key=f"q{v}", use_container_width=True,
                     on_click=lambda v=v: st.session_state.__setitem__("cash_in", v))
        cash = st.number_input("Uang diterima", min_value=0, step=1000, key="cash_in")
        kem = cash - t["total"]
        st.markdown(f"**Kembalian:** {rp(kem) if kem >= 0 else '<span style=\"color:#B4322F\">Kurang ' + rp(-kem) + '</span>'}", unsafe_allow_html=True)
        ready = kem >= 0
    else:
        svg = segno.make(f"SELARAS|{txid}|{t['total']}").svg_inline(scale=6, dark="#10241A", border=2)
        st.markdown(f"<div style='width:220px;margin:0 auto;background:#fff;padding:10px;border-radius:18px'>{svg}</div>", unsafe_allow_html=True)
        st.caption("Kode ini contoh dan belum terhubung ke penyedia QRIS. Setelah pelanggan membayar lewat QRIS toko, kasir menekan konfirmasi.")
        ready = True
    if st.button("Selesaikan pembayaran" if method == "Tunai" else "Konfirmasi pembayaran diterima", type="primary", disabled=not ready, use_container_width=True):
        finalize(store, ls, t, method, cash, txid)


def finalize(store, ls, t, method, cash, txid):
    prods = store.read("products").set_index("id")  # baca ulang: stok bisa berubah sejak keranjang dibuat
    need: dict[int, int] = {}
    for l in ls:
        for m in l["members"]:
            need[m] = need.get(m, 0) + l["q"]
    short = [prods.loc[m, "name"] for m, q in need.items() if m not in prods.index or prods.loc[m, "stock"] < q]
    if short:
        st.error("Stok tidak cukup untuk: " + ", ".join(short) + ". Perbarui keranjang.")
        return
    for m, q in need.items():
        prods.loc[m, "stock"] -= q
    store.write("products", prods.reset_index())
    items = [dict(type=l["t"], name=l["name"], qty=l["q"], value=l["unit"] * l["q"], saved=(l["normal"] - l["unit"]) * l["q"],
                  members=[prods.loc[m, "name"] for m in l["members"]]) for l in ls]
    ts = now()
    store.append("transactions", dict(id=txid, ts=ts.isoformat(), cashier=auth.current_user()["username"], method=method, subtotal=t["sub"],
                                      tax=t["tax"], total=t["total"], cash=cash, items=json.dumps(items)))
    st.session_state["receipt"] = dict(id=txid, ts=ts, method=method, cash=cash, t=t, ls=ls)
    st.session_state["cart"] = []
    for k in ("txid", "cash_in", "pay_method"):
        st.session_state.pop(k, None)
    st.rerun()


def show_receipt():
    r = st.session_state["receipt"]
    with ui.card():
        st.markdown(f"#### :green[Pembayaran berhasil]  \n{r['id']} | {r['method']} | {r['ts']:%H.%M}")
        for l in r["ls"]:
            st.markdown(f"<div class='receipt' style='display:flex;justify-content:space-between'><span>{l['q']} x {l['name']}</span><span>{rp(l['unit'] * l['q'])}</span></div>", unsafe_allow_html=True)
        t = r["t"]
        st.markdown(f"<div class='receipt' style='border-top:1px dashed #EBDDB2;margin-top:6px;padding-top:6px'>Subtotal {rp(t['sub'])} | PPN 11% {rp(t['tax'])} | <b>Total {rp(t['total'])}</b>"
                    + (f" | Tunai {rp(r['cash'])} | <b>Kembalian {rp(r['cash'] - t['total'])}</b>" if r["method"] == "Tunai" else "") + "</div>", unsafe_allow_html=True)
        if st.button("Transaksi baru", type="primary"):
            st.session_state.pop("receipt")
            st.rerun()


# ---------- halaman ----------
def bundle_card(r):
    ok = r["in_catalog"] and r["available"] > 0
    with ui.card("bundle"):
        st.markdown(f"<div class='pname'>{r['name_a']}<br><span style='color:#C4175F'>+</span> {r['name_b']}</div>", unsafe_allow_html=True)
        st.markdown(f"<span class='strike'>{rp(r['normal'])}</span> <span class='price' style='font-size:1.45rem'>{rp(r['price'])}</span>", unsafe_allow_html=True)
        if r["discount"]:
            st.markdown(ui.badge(f"Hemat {rp(r['normal'] - r['price'])}", "ok"), unsafe_allow_html=True)
        if ok:
            st.markdown(f"<span class='{'stk-warn' if r['available'] <= 10 else 'stk-ok'}'>Tersedia {r['available']} paket</span>", unsafe_allow_html=True)
        else:
            empty = r["name_a"] if r["stock_a"] == 0 else r["name_b"]
            st.markdown(f"<span class='stk-bad'>Tidak bisa dibeli, stok {empty} habis</span>" if r["in_catalog"] else "<span class='stk-bad'>Barang belum ada di inventori</span>", unsafe_allow_html=True)
        st.button("Tambah paket" if ok else "Habis", key=f"b_{r['key']}", disabled=not ok, type="primary", use_container_width=True,
                  on_click=add_bundle, args=(r["key"],))


def render():
    store = get_store()
    st.session_state["_prods"] = prods = store.read("products")
    bdf = bundles.build(store)
    st.session_state["_bdf"] = bdf
    ui.page_title("Kasir")
    if "receipt" in st.session_state:
        show_receipt()
    main, side = st.columns([2.2, 1], gap="large")

    with main:
        act = bdf[bdf["active"]].copy()
        if not act.empty:
            act["ok"] = act["in_catalog"] & (act["available"] > 0)
            act = act.sort_values(["ok", "confidence"], ascending=[False, False])
            h1, h2 = st.columns([3, 2], vertical_alignment="center")
            h1.subheader("Paket bundling")
            h2.markdown(ui.badge("Sering dibeli bersamaan", "pink"), unsafe_allow_html=True)
            with st.container(key="bundle-strip"):
                for _, r in act.iterrows():
                    bundle_card(r)
        st.subheader("Produk")
        q = st.text_input("Cari produk", placeholder="Cari produk", label_visibility="collapsed", key="pos_q")
        cats = ["Semua"] + sorted(prods["category"].unique())
        cat = st.pills("Kategori", cats, default="Semua", label_visibility="collapsed", key="pos_cat") or "Semua"
        v = prods[prods["name"].str.contains(q, case=False, regex=False)] if q else prods
        if cat != "Semua":
            v = v[v["category"] == cat]
        limit = st.session_state.setdefault("pos_limit", 12)
        cols = st.columns(3)
        for i, (_, p) in enumerate(v.head(limit).iterrows()):
            with cols[i % 3], ui.card():
                st.markdown(ui.product_tile(p["category"]) + f"<div class='pname'>{p['name']}</div><div class='pcat'>{p['category']}</div>"
                            f"<div class='prow'><span class='price'>{rp(p['price'])}</span>{ui.stock_badge(int(p['stock']), int(p['min_stock']))}</div>",
                            unsafe_allow_html=True)
                st.button("Tambah", key=f"p_{p['id']}", disabled=used(int(p["id"])) >= int(p["stock"]), use_container_width=True,
                          on_click=add_product, args=(int(p["id"]),))
        if len(v) > limit:
            st.button(f"Tampilkan lebih banyak ({len(v) - limit})", on_click=lambda: st.session_state.__setitem__("pos_limit", limit + 12))
        if v.empty:
            st.info("Produk tidak ditemukan.")

    with side, ui.card("cart"):
        st.subheader("Keranjang")
        ls = lines()
        if not ls:
            st.caption("Keranjang kosong. Pilih paket atau produk untuk memulai.")
        for l in ls:
            st.markdown(f"**{l['name']}**  \n{rp(l['unit'])} x {l['q']} = **{rp(l['unit'] * l['q'])}**")
            if l["t"] == "b" and l["normal"] > l["unit"]:
                st.markdown(ui.badge(f"Hemat {rp((l['normal'] - l['unit']) * l['q'])}", "ok"), unsafe_allow_html=True)
            c = st.columns([1, 1, 1, 1])
            c[0].button("", icon=":material/remove:", key=f"m{l['i']}", on_click=change_qty, args=(l["i"], -1), use_container_width=True)
            c[1].markdown(f"<div style='text-align:center;padding-top:6px;font-weight:700'>{l['q']}</div>", unsafe_allow_html=True)
            c[2].button("", icon=":material/add:", key=f"a{l['i']}", on_click=change_qty, args=(l["i"], 1), use_container_width=True)
            c[3].button("", icon=":material/delete:", key=f"d{l['i']}", on_click=remove_line, args=(l["i"],), use_container_width=True)
        t = totals(ls)
        st.divider()
        st.markdown(f"Subtotal: **{rp(t['sub'])}**")
        if t["save"]:
            st.markdown(f":green[Sudah hemat paket: {rp(t['save'])}]")
        st.markdown(f"PPN 11%: **{rp(t['tax'])}**")
        st.markdown(f"<div class='price' style='font-size:1.8rem'>Total {rp(t['total'])}</div>", unsafe_allow_html=True)
        if st.button("Bayar", type="primary", disabled=not ls, use_container_width=True):
            checkout()