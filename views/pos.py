import json
import uuid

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


def in_cart_qty(pid: int) -> int:
    for c in _cart():
        if c["t"] == "p" and c["id"] == pid:
            return c["q"]
    return 0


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
            out.append(
                dict(
                    i=i,
                    t="b",
                    name=f"Paket: {r['name_a']} + {r['name_b']}",
                    unit=int(r["price"]),
                    normal=int(r["normal"]),
                    q=c["q"],
                    members=[int(r["id_a"]), int(r["id_b"])],
                )
            )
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
    st.markdown(f"<div class='disp num' style='font-size:2.4rem;font-weight:600;margin-bottom:8px'>{rp(t['total'])}</div>", unsafe_allow_html=True)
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
            c.button(
                "Uang pas" if v == t["total"] else rp(v),
                key=f"q{v}",
                use_container_width=True,
                on_click=lambda v=v: st.session_state.__setitem__("cash_in", v),
            )
        cash = st.number_input("Uang diterima", min_value=0, step=1000, key="cash_in")
        kem = cash - t["total"]
        kem_cls = "dlg-kem-bad" if kem < 0 else "dlg-kem-ok"
        kem_txt = rp(kem) if kem >= 0 else f"Kurang {rp(-kem)}"
        st.markdown(
            f"<div style='display:flex;justify-content:space-between;align-items:baseline;background:var(--surface2);padding:12px 16px;border-radius:14px;margin:8px 0 12px'>"
            f"<span style='color:var(--ink2)'>Kembalian</span>"
            f"<b class='disp num {kem_cls}' style='font-size:1.35rem'>{kem_txt}</b></div>",
            unsafe_allow_html=True,
        )
        ready = kem >= 0
    else:
        svg = segno.make(f"SELARAS|{txid}|{t['total']}").svg_inline(scale=6, dark="#10241A", border=2)
        st.markdown(
            f"<div style='width:210px;margin:8px auto;background:#fff;padding:12px;border-radius:20px;box-shadow:var(--shadow)'>{svg}</div>",
            unsafe_allow_html=True,
        )
        st.caption("Kode ini contoh dan belum terhubung ke penyedia QRIS. Setelah pelanggan membayar lewat QRIS toko, kasir menekan konfirmasi.")
        ready = True
    if st.button("Selesaikan pembayaran" if method == "Tunai" else "Konfirmasi pembayaran diterima", type="primary", disabled=not ready, use_container_width=True):
        finalize(store, ls, t, method, cash, txid)


def finalize(store, ls, t, method, cash, txid):
    prods = store.read("products").set_index("id")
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
    items = [
        dict(
            type=l["t"],
            name=l["name"],
            qty=l["q"],
            value=l["unit"] * l["q"],
            saved=(l["normal"] - l["unit"]) * l["q"],
            members=[prods.loc[m, "name"] for m in l["members"]],
        )
        for l in ls
    ]
    ts = now()
    store.append(
        "transactions",
        dict(
            id=txid,
            ts=ts.isoformat(),
            cashier=auth.current_user()["username"],
            method=method,
            subtotal=t["sub"],
            tax=t["tax"],
            total=t["total"],
            cash=cash,
            items=json.dumps(items),
        ),
    )
    st.session_state["receipt"] = dict(id=txid, ts=ts, method=method, cash=cash, t=t, ls=ls)
    st.session_state["cart"] = []
    for k in ("txid", "cash_in", "pay_method"):
        st.session_state.pop(k, None)
    st.rerun()


def show_receipt():
    r = st.session_state["receipt"]
    with st.container(key="payment-success"), ui.card():
        st.markdown(
            f"<div style='text-align:center;margin-bottom:10px'>"
            f"<span class='badge ok'>{ui.icon('check', 14)} Pembayaran berhasil</span>"
            f"<div style='color:var(--ink3);font-size:.82rem;margin-top:4px'>{ui.esc(r['id'])} | {ui.esc(r['method'])} | {r['ts']:%H.%M}</div></div>",
            unsafe_allow_html=True,
        )
        lines_html = "".join(
            f"<div style='display:flex;justify-content:space-between;gap:12px;margin:4px 0'>"
            f"<span>{l['q']} x {ui.esc(l['name'])}</span><span>{rp(l['unit'] * l['q'])}</span></div>"
            for l in r["ls"]
        )
        t = r["t"]
        cash_html = (
            f"<div style='display:flex;justify-content:space-between'><span>Tunai</span><span>{rp(r['cash'])}</span></div>"
            f"<div style='display:flex;justify-content:space-between'><b>Kembalian</b><b>{rp(r['cash'] - t['total'])}</b></div>"
            if r["method"] == "Tunai"
            else ""
        )
        st.markdown(
            f"<div class='receipt'>{lines_html}"
            f"<div style='border-top:1px dashed var(--line);margin-top:8px;padding-top:8px;display:grid;gap:4px'>"
            f"<div style='display:flex;justify-content:space-between'><span style='color:var(--ink2)'>Subtotal</span><span>{rp(t['sub'])}</span></div>"
            f"<div style='display:flex;justify-content:space-between'><span style='color:var(--ink2)'>PPN 11%</span><span>{rp(t['tax'])}</span></div>"
            f"<div style='display:flex;justify-content:space-between'><b>Total</b><b>{rp(t['total'])}</b></div>"
            f"{cash_html}</div></div>",
            unsafe_allow_html=True,
        )
        if st.button("Transaksi baru", type="primary", use_container_width=True):
            st.session_state.pop("receipt")
            st.rerun()


# ---------- halaman ----------
def bundle_card(r):
    in_cat = bool(r["in_catalog"])
    rem_a = max(0, int(r["stock_a"]) - used(int(r["id_a"]))) if in_cat else 0
    rem_b = max(0, int(r["stock_b"]) - used(int(r["id_b"]))) if in_cat else 0
    rem_avail = min(rem_a, rem_b)
    ok = in_cat and rem_avail > 0
    with ui.card("bundle"):
        st.markdown(
            f"<div class='bname'>{ui.esc(r['name_a'])}</div>"
            f"<div style='color:var(--pink-ink);margin:2px 0;line-height:1'>{ui.icon('plus', 15)}</div>"
            f"<div class='bname' style='margin-bottom:4px'>{ui.esc(r['name_b'])}</div>",
            unsafe_allow_html=True,
        )
        if ok:
            cls = "stk-warn" if rem_avail <= 10 else "stk-ok"
            st.markdown(f"<div class='{cls}' style='margin-bottom:6px'>Tersedia {rem_avail} paket</div>", unsafe_allow_html=True)
        elif not in_cat:
            st.markdown("<div class='stk-bad' style='margin-bottom:6px'>Barang belum ada di inventori</div>", unsafe_allow_html=True)
        elif int(r["stock_a"]) <= 0 or int(r["stock_b"]) <= 0:
            empty = r["name_a"] if r["stock_a"] <= 0 else r["name_b"]
            st.markdown(f"<div class='stk-bad' style='margin-bottom:6px'>Tidak bisa dibeli, stok {ui.esc(empty)} habis</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='stk-bad' style='margin-bottom:6px'>Stok habis (sudah di keranjang)</div>", unsafe_allow_html=True)

        strike = f"<span class='strike'>{rp(r['normal'])}</span> " if r["discount"] else ""
        save_badge = ui.badge(f"Hemat {rp(r['normal'] - r['price'])}", "ok") if r["discount"] else ui.badge("Paket", "neutral")
        st.markdown(
            f"<div style='display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-bottom:8px'>"
            f"{strike}<span class='disp num' style='font-size:1.35rem;font-weight:600'>{rp(r['price'])}</span></div>"
            f"<div style='margin-bottom:8px'>{save_badge}</div>",
            unsafe_allow_html=True,
        )
        st.button(
            "Tambah" if ok else "Habis",
            key=f"b_{r['key']}",
            disabled=not ok,
            type="primary",
            use_container_width=True,
            on_click=add_bundle,
            args=(r["key"],),
        )


@st.fragment
def render():
    st.session_state["_card_n"] = 0
    store = get_store()
    st.session_state["_prods"] = prods = store.read("products")
    bdf = bundles.build(store)
    st.session_state["_bdf"] = bdf
    ui.page_title("Kasir")
    if "receipt" in st.session_state:
        show_receipt()
    main, side = st.columns([2.25, 1], gap="large")

    with main:
        act = bdf[bdf["active"]].copy()
        if not act.empty:
            act["ok"] = act["in_catalog"] & (act["available"] > 0)
            act = act.sort_values(["ok", "confidence"], ascending=[False, False])
            st.markdown(
                f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px'>"
                f"<h3 style='margin:0'>Paket bundling</h3>{ui.badge('Rekomendasi pelanggan', 'pink')}</div>",
                unsafe_allow_html=True,
            )
            with st.container(key="bundle-strip"):
                for _, r in act.iterrows():
                    bundle_card(r)

        q = st.text_input("Cari produk", placeholder="Cari produk", label_visibility="collapsed", key="pos_q", live=True)
        cats = ["Semua"] + sorted(prods["category"].unique())
        cat = st.pills("Kategori", cats, default="Semua", label_visibility="collapsed", key="pos_cat") or "Semua"
        v = prods[prods["name"].str.contains(q, case=False, regex=False)] if q else prods
        if cat != "Semua":
            v = v[v["category"] == cat]
        limit = st.session_state.setdefault("pos_limit", 12)
        records = list(v.head(limit).iterrows())
        for row_start in range(0, len(records), 3):
            cols = st.columns(3, gap="medium")
            for col_idx, (_, p) in enumerate(records[row_start : row_start + 3]):
                pid = int(p["id"])
                stock, min_stock = int(p["stock"]), int(p["min_stock"])
                rem_stock = max(0, stock - used(pid))
                stk_cls = "stk-bad" if rem_stock <= 0 else ("stk-warn" if rem_stock <= min_stock else "stk-ok")
                stk_txt = "Stok habis" if rem_stock <= 0 else f"Stok {rem_stock}"
                qty_in = in_cart_qty(pid)
                qty_badge = ui.badge(f"{qty_in}x", "ok") if qty_in else ""
                with cols[col_idx], ui.card():
                    st.markdown(
                        ui.product_tile(p["category"])
                        + f"<div class='pname'>{ui.esc(p['name'])}</div>"
                        + f"<div class='pcat'>{ui.esc(p['category'])}</div>"
                        + f"<div class='{stk_cls}'>{stk_txt}</div>"
                        + f"<div class='prow'><span class='price'>{rp(p['price'])}</span>{qty_badge}</div>",
                        unsafe_allow_html=True,
                    )
                    st.button(
                        "Tambah",
                        key=f"p_{pid}",
                        disabled=rem_stock <= 0,
                        use_container_width=True,
                        on_click=add_product,
                        args=(pid,),
                    )
        if len(v) > limit:
            st.button(f"Tampilkan lebih banyak ({len(v) - limit})", on_click=lambda: st.session_state.__setitem__("pos_limit", limit + 12))
        if v.empty:
            st.info("Produk tidak ditemukan.")

    with side, ui.card("cart"):
        st.subheader("Keranjang")
        ls = lines()
        if not ls:
            st.markdown(
                f"<div class='cart-empty'>{ui.icon('cart', 32)}"
                f"<b>Keranjang kosong</b><span>Pilih paket atau produk untuk memulai.</span></div>",
                unsafe_allow_html=True,
            )
        for l in ls:
            save_html = f" {ui.badge(f'Hemat {rp((l['normal'] - l['unit']) * l['q'])}', 'ok')}" if l["t"] == "b" and l["normal"] > l["unit"] else ""
            st.markdown(
                f"<div style='display:grid;grid-template-columns:1fr auto;gap:2px 10px;padding-top:8px;border-top:1px solid var(--line)'>"
                f"<div style='font-weight:600;font-size:.88rem;line-height:1.3'>{ui.esc(l['name'])}{save_html}</div>"
                f"<div class='num' style='font-weight:700;text-align:right;font-size:.9rem'>{rp(l['unit'] * l['q'])}</div>"
                f"<div class='num' style='font-size:.78rem;color:var(--ink3)'>{rp(l['unit'])}</div></div>",
                unsafe_allow_html=True,
            )
            c = st.columns([1, 0.8, 1, 1], vertical_alignment="center")
            c[0].button("", icon=":material/remove:", key=f"m{l['i']}", on_click=change_qty, args=(l["i"], -1), use_container_width=True)
            c[1].markdown(f"<div class='num' style='text-align:center;font-weight:700'>{l['q']}</div>", unsafe_allow_html=True)
            c[2].button("", icon=":material/add:", key=f"a{l['i']}", on_click=change_qty, args=(l["i"], 1), use_container_width=True)
            c[3].button("", icon=":material/delete:", key=f"d{l['i']}", on_click=remove_line, args=(l["i"],), use_container_width=True)

        t = totals(ls)
        save_row = f"<div class='ln save'><span>Sudah hemat paket</span><span>{rp(t['save'])}</span></div>" if t["save"] else ""
        st.markdown(
            f"<div class='cart-tot num'>"
            f"<div class='ln'><span>Subtotal</span><span>{rp(t['sub'])}</span></div>"
            f"{save_row}"
            f"<div class='ln'><span>PPN 11%</span><span>{rp(t['tax'])}</span></div>"
            f"<div class='grand'><span>Total</span><span>{rp(t['total'])}</span></div></div>",
            unsafe_allow_html=True,
        )
        if st.button("Bayar", type="primary", disabled=not ls, use_container_width=True):
            checkout()
