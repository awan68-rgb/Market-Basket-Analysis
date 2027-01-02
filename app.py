"""Selaras POS: kasir, inventori, dan rekomendasi bisnis (Market Basket Analysis).

Jalankan:  streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Selaras", page_icon="assets/favicon.svg", layout="wide", initial_sidebar_state="auto")

from selaras import auth, motion, ui  # noqa: E402
from selaras.core import DEFAULT_HOME, ROLES  # noqa: E402
from selaras.store import get_store  # noqa: E402
from views import access, bundling, dashboard, inventory, login, pos, revenue  # noqa: E402

store = get_store()
user = auth.current_user()
ui.inject(show_sidebar=bool(user))
motion.inject()

if not user:
    if auth.login_google(store) == "ok":
        st.session_state["_just_logged_in"] = True
        st.rerun()
    st.navigation([st.Page(login.render, title="Masuk", url_path="masuk")], position="hidden").run()
    st.stop()

just_logged_in = st.session_state.pop("_just_logged_in", False)

P = {
    "dashboard": st.Page(dashboard.render, title="Dashboard", icon=":material/space_dashboard:", url_path="dashboard"),
    "pendapatan": st.Page(revenue.render, title="Pendapatan", icon=":material/show_chart:", url_path="pendapatan"),
    "bundling": st.Page(bundling.render, title="Rekomendasi bisnis", icon=":material/lightbulb:", url_path="rekomendasi"),
    "akses": st.Page(access.render, title="Hak akses user", icon=":material/group:", url_path="hak-akses"),
    "pos": st.Page(pos.render, title="Kasir (POS)", icon=":material/point_of_sale:", url_path="pos"),
    "inventori": st.Page(inventory.render, title="Inventori", icon=":material/inventory_2:", url_path="inventori"),
}
st.session_state["_pages"] = P
MENU = {
    "admin": ["dashboard", "pendapatan", "bundling", "akses"],
    "kasir": ["pos"],
    "gudang": ["inventori"],
}[user["role"]]  # setiap peran hanya mendapat halamannya sendiri

st.logo("assets/logo.svg", size="large")
nav = st.navigation([P[k] for k in MENU])
with st.sidebar:
    initial = user["name"][0]
    st.markdown(
        f'<div class="me-card"><span class="av">{initial}</span>'
        f'<div><b>{user["name"]}</b><span class="r">{ROLES[user["role"]]}</span></div></div>',
        unsafe_allow_html=True,
    )
    if st.button(
        "Mode terang" if ui.is_dark() else "Mode gelap",
        icon=":material/light_mode:" if ui.is_dark() else ":material/dark_mode:",
        key="theme_btn",
        use_container_width=True,
    ):
        ui.toggle_theme()
        st.rerun()
    if st.button("Keluar", icon=":material/logout:", use_container_width=True):
        auth.logout()
        st.rerun()
st.session_state["_card_n"] = 0
nav.run()
if just_logged_in:
    ui.login_reveal()