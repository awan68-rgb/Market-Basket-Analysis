import streamlit as st

from selaras import auth, ui
from selaras.store import get_store


def render():
    store = get_store()
    guest = st.session_state.get("guest")
    if guest:
        return no_access(guest)
    left, right = st.columns([1, 1], gap="large", vertical_alignment="center")
    with left:
        st.markdown(
            f'<div class="login-art"><div class="brand">{ui.logo(36)}<span>Selaras<small>Selaras Home &amp; Gift</small></span></div>'
            '<svg class="rings" viewBox="0 0 32 28" fill="none"><circle cx="11" cy="14" r="8" stroke="#FFF5DA" stroke-width="1.2"/>'
            '<circle cx="21" cy="14" r="8" stroke="#FFF5DA" stroke-width="1.2"/></svg></div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown("<h2 style='margin:0;font-size:1.9rem!important'>Masuk ke Selaras</h2>", unsafe_allow_html=True)
        st.caption("Gunakan akun yang sudah didaftarkan admin.")
        if auth.google_enabled():
            st.button("Masuk dengan Google", on_click=st.login, args=["google"], use_container_width=True, icon=":material/account_circle:")
            st.markdown("<div class='overline' style='text-align:center;margin:8px 0'>atau dengan username</div>", unsafe_allow_html=True)
        with st.form("login", border=False):
            u = st.text_input("Username", placeholder="mis. kasir")
            p = st.text_input("Kata sandi", type="password", placeholder="Masukkan kata sandi")
            ok = st.form_submit_button("Masuk", type="primary", use_container_width=True)
        if ok:
            good, msg = auth.login_password(store, u, p)
            if good:
                st.rerun()
            st.error(msg)


def no_access(email: str):
    st.markdown(
        f"""<div class="noacc"><div class="lockbox"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg></div>
<h2>Belum punya hak akses</h2>
<p>Akun Anda belum punya hak akses. Silakan hubungi admin untuk meminta hak akses.</p>
<p class="overline">Akun yang dipakai</p><p><b>{email}</b></p></div>""",
        unsafe_allow_html=True,
    )
    c = st.columns([1, 1.4, 1])[1]
    with c:
        st.caption("Permintaan Anda sudah muncul di halaman Hak akses user milik admin.")
        if st.button("Kembali ke halaman masuk", type="primary", use_container_width=True):
            auth.logout()
            st.rerun()
