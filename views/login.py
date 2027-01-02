import streamlit as st

from selaras import auth, ui
from selaras.store import get_store


def render():
    store = get_store()
    guest = st.session_state.get("guest")
    if guest:
        return no_access(guest)
    _, tcol = st.columns([5, 1], vertical_alignment="center")
    with tcol:
        if st.button(
            "Terang" if ui.is_dark() else "Gelap",
            icon=":material/light_mode:" if ui.is_dark() else ":material/dark_mode:",
            key="login_theme_btn",
            use_container_width=True,
        ):
            ui.toggle_theme()
            st.rerun()
    with st.container(key="login-shell"):
        left, right = st.columns([1.05, 1], gap="small", vertical_alignment="center")
        with left:
            st.markdown(
                f'<div class="login-art">'
                f'<div class="brand">{ui.logo(36)}<span>Selaras<small>Selaras Home &amp; Gift</small></span></div>'
                f'<div><h1>A better way to run your store.</h1>'
                f'<p>Keep your products, sales, and daily operations organized in one place.</p></div>'
                f'<svg class="rings" viewBox="0 0 32 28" fill="none" aria-hidden="true">'
                f'<circle cx="11" cy="14" r="8" stroke="currentColor" stroke-width="1.2"/>'
                f'<circle cx="21" cy="14" r="8" stroke="currentColor" stroke-width="1.2"/></svg>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with right:
            st.markdown("<h2 class='disp' style='font-size:1.85rem!important;margin:0!important'>Masuk ke Selaras</h2>", unsafe_allow_html=True)
            st.markdown("<p style='color:var(--ink2);margin:6px 0 18px;font-size:.94rem'>Gunakan akun yang sudah didaftarkan admin.</p>", unsafe_allow_html=True)
            if auth.google_enabled():
                st.button("Masuk dengan Google", on_click=st.login, args=["google"], use_container_width=True, icon=":material/account_circle:")
                st.markdown("<div class='login-sep'>atau dengan username</div>", unsafe_allow_html=True)
            with st.form("login", border=False):
                u = st.text_input("Username", placeholder="mis. kasir")
                p = st.text_input("Kata sandi", type="password", placeholder="Masukkan kata sandi")
                ok = st.form_submit_button("Masuk", type="primary", use_container_width=True)
            if ok:
                good, msg = auth.login_password(store, u, p)
                if good:
                    st.session_state["_just_logged_in"] = True
                    st.rerun()
                st.error(msg)


def no_access(email: str):
    st.markdown(
        f'<div class="noacc">'
        f'<div class="lockbox">{ui.icon("lock", 34)}</div>'
        f'<h2 class="disp" style="font-size:1.6rem!important;margin:0 0 8px!important">Belum punya hak akses</h2>'
        f'<p style="color:var(--ink2);margin:0 0 16px">Akun Anda belum punya hak akses. Silakan hubungi admin untuk meminta hak akses.</p>'
        f'<div style="background:var(--surface2);border-radius:14px;padding:12px 16px;text-align:left;font-size:.88rem">'
        f'<div style="color:var(--ink3);font-size:.78rem">Akun yang dipakai</div>'
        f'<b>{ui.esc(email)}</b></div></div>',
        unsafe_allow_html=True,
    )
    c = st.columns([1, 1.35, 1])[1]
    with c:
        st.caption("Permintaan Anda sudah muncul di halaman Hak akses user milik admin.")
        if st.button("Kembali ke halaman masuk", type="primary", use_container_width=True):
            auth.logout()
            st.rerun()
