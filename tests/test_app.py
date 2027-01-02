"""Uji alur utama dengan Streamlit AppTest. Memakai penyimpanan lokal sementara (data/local dihapus tiap uji)."""
import shutil
import sys
import tempfile
from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import selaras.store as store_module

_TEST_TEMP = tempfile.TemporaryDirectory(prefix="selaras-test-")
_TEST_ROOT = Path(_TEST_TEMP.name)
(_TEST_ROOT / "data").mkdir(parents=True)
for _filename in ("seed_products.csv", "mba_rules.joblib"):
    shutil.copy2(ROOT / "data" / _filename, _TEST_ROOT / "data" / _filename)
store_module.ROOT = _TEST_ROOT
LOCAL = _TEST_ROOT / "data" / "local"


def reset():
    shutil.rmtree(LOCAL, ignore_errors=True)
    st.cache_resource.clear()


def app():
    reset()
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    return at.run()


def submit(at):
    next(b for b in at.button if b.proto.form_id).click()
    return at.run()


def login(at, u, p):
    at.text_input[0].set_value(u)
    at.text_input[1].set_value(p)
    return submit(at)


def view(module: str, user: dict, state: dict | None = None):
    """Jalankan satu halaman langsung dengan pengguna tertentu."""
    at = AppTest.from_string(f"import sys; sys.path.insert(0, {str(ROOT)!r})\nfrom views import {module}\n{module}.render()", default_timeout=60)
    at.session_state["user"] = user
    for k, v in (state or {}).items():
        at.session_state[k] = v
    return at.run()


ADMIN = dict(email="rina.admin@selaras.id", username="admin", name="Rina", role="admin", active=True, pw_hash="")
KASIR = dict(email="dewi.kasir@gmail.com", username="kasir", name="Dewi", role="kasir", active=True, pw_hash="")
GUDANG = dict(email="bagas.gudang@gmail.com", username="gudang", name="Bagas", role="gudang", active=True, pw_hash="")


def test_wrong_password_and_inactive():
    at = app()
    login(at, "kasir", "salah")
    assert at.error and "salah" in at.error[0].value.lower() and not at.exception


def test_each_role_sees_only_its_pages():
    at = app()
    login(at, "admin", "admin123")
    assert not at.exception, at.exception
    assert any(m.label == "Pendapatan hari ini" for m in at.metric)
    at = app()
    login(at, "kasir", "kasir123")
    assert not at.exception, at.exception
    assert "Keranjang" in [h.value for h in at.subheader]
    at = app()
    login(at, "gudang", "gudang123")
    assert not at.exception, at.exception
    assert any(m.label == "Jenis barang" for m in at.metric)


def test_admin_views_render():
    app()
    for m in ("revenue", "bundling", "access", "dashboard"):
        at = view(m, ADMIN)
        assert not at.exception, (m, at.exception)


def test_bundle_toggle_saves_and_updates_cashier_status():
    app()
    from selaras import bundles
    from selaras.store import get_store

    store = get_store()
    first = bundles.build(store).iloc[0]
    at = view("bundling", ADMIN)
    toggle = at.toggle[0]
    toggle.set_value(not toggle.value)
    at.run()

    saved = store.read("bundles").set_index("key").loc[first["key"]]
    assert bool(saved["active"]) == (not bool(first["active"]))
    updated = bundles.build(store)
    active_count = int(updated["active"].sum())
    assert any(f"{active_count} dari {len(updated)} paket aktif di kasir" in m.value for m in at.markdown)
    assert not at.exception, at.exception

    discount = at.selectbox[0]
    new_discount = 20 if discount.value != 20 else 15
    discount.set_value(new_discount)
    at.run()
    saved = store.read("bundles").set_index("key").loc[first["key"]]
    assert int(saved["discount"]) == new_discount
    assert not at.exception, at.exception


def test_inventory_view():
    app()
    at = view("inventory", GUDANG)
    assert not at.exception, at.exception


def test_pos_bundle_purchase_and_stock():
    """Aktifkan paket, beli lewat kasir, cek total dan stok berkurang; paket dengan stok habis tidak bisa dibeli."""
    app()
    from selaras import bundles
    from selaras.store import get_store

    store = get_store()
    b = store.read("bundles")
    df = bundles.build(store)
    ok = df[df["in_catalog"] & (df["available"] > 0)].iloc[0]
    zero = df[df["in_catalog"] & (df["available"] == 0)].iloc[0]
    rows = [dict(key=ok["key"], active=True, discount=10), dict(key=zero["key"], active=True, discount=10)]
    store.write("bundles", __import__("pandas").DataFrame(rows))

    at = view("pos", KASIR)
    assert not at.exception, at.exception
    btn = {b.key: b for b in at.button}
    assert btn[f"b_{zero['key']}"].disabled  # stok habis -> tidak bisa dibeli
    assert not btn[f"b_{ok['key']}"].disabled
    btn[f"b_{ok['key']}"].click()
    at.run()
    cart = at.session_state["cart"]
    assert cart == [{"t": "b", "key": ok["key"], "q": 1}]
    from views import pos

    prods_before = store.read("products").set_index("id")
    ls = []
    # hitung total manual: harga paket + PPN 11%
    expected_sub = int(ok["price"])
    page_text = " ".join(m.value for m in at.markdown)
    assert f"Total Rp{(expected_sub + round(expected_sub * 0.11)):,}".replace(",", ".") in page_text.replace("\n", " ")
    # selesaikan: panggil finalize lewat fungsi (dialog tidak bisa diklik di AppTest)
    ls = [dict(i=0, t="b", name="x", unit=expected_sub, normal=int(ok["normal"]), q=1, members=[int(ok["id_a"]), int(ok["id_b"])])]
    t = dict(sub=expected_sub, save=int(ok["normal"]) - expected_sub, tax=round(expected_sub * 0.11), total=expected_sub + round(expected_sub * 0.11), n=1)
    # jalankan finalize di dalam konteks AppTest agar session_state tersedia
    code = f"""
import sys; sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from selaras.store import get_store
from views import pos
st.session_state['user'] = {KASIR!r}
if 'done' not in st.session_state:
    st.session_state['done'] = 1
    pos.finalize(get_store(), {ls!r}, {t!r}, 'Tunai', {t['total'] + 20000}, 'TEST-1')
"""
    at2 = AppTest.from_string(code, default_timeout=60).run()
    after = store.read("products").set_index("id")
    for pid in (int(ok["id_a"]), int(ok["id_b"])):
        assert after.loc[pid, "stock"] == prods_before.loc[pid, "stock"] - 1
    tx = store.read("transactions")
    assert tx.iloc[-1]["id"] == "TEST-1" and int(tx.iloc[-1]["total"]) == t["total"]


def test_new_user_cannot_login_without_active():
    app()
    from selaras.store import get_store
    from selaras.security import hash_password
    store = get_store()
    store.append("users", dict(email="x@y.com", username="nonaktif", name="X", role="kasir", active=False, pw_hash=hash_password("abc12345")))
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    login(at, "nonaktif", "abc12345")
    assert at.error and "dinonaktifkan" in at.error[0].value
