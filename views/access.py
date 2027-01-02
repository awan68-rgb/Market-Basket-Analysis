import streamlit as st

from selaras import auth, ui
from selaras.core import ROLE_FROM_LABEL, ROLES
from selaras.security import hash_password
from selaras.store import get_store


def render():
    store = get_store()
    me = auth.current_user()
    ui.page_title("Hak akses user", "Akun hanya dibuat oleh admin. Tidak ada pendaftaran sendiri.")
    users = store.read("users")

    with ui.card():
        a, b = st.columns([3, 1], vertical_alignment="center")
        a.subheader("Pengguna")
        if b.button("Tambah pengguna", icon=":material/add:", type="primary", use_container_width=False, key="access_add_user"):
            add_user()
        v = users.copy()
        v["role"] = v["role"].map(ROLES)
        ed = v.copy()
        widths = [1.15, 1.8, 1, 1.2, 0.65]
        with st.container(key="access-users-table"):
            with st.container(key="access-users-header"):
                headers = st.columns(widths, gap="small", vertical_alignment="center")
                for col, label in zip(headers, ("Nama", "Email", "Username", "Peran", "Aktif")):
                    col.markdown(f'<div class="access-table-heading">{label}</div>', unsafe_allow_html=True)
            for idx, row in v.iterrows():
                with st.container(key=f"access-users-row-{idx}"):
                    cols = st.columns(widths, gap="small", vertical_alignment="center")
                    cols[0].markdown(f'<div class="access-table-cell">{ui.esc(row["name"])}</div>', unsafe_allow_html=True)
                    cols[1].markdown(f'<div class="access-table-cell">{ui.esc(row["email"])}</div>', unsafe_allow_html=True)
                    cols[2].markdown(f'<div class="access-table-cell">{ui.esc(row["username"])}</div>', unsafe_allow_html=True)
                    ed.at[idx, "role"] = cols[3].selectbox(
                        f"Peran untuk {row['name']}",
                        list(ROLES.values()),
                        index=list(ROLES.values()).index(row["role"]),
                        key=f"access_role_{idx}",
                        label_visibility="collapsed",
                    )
                    ed.at[idx, "active"] = cols[4].checkbox(
                        f"Aktifkan akun {row['name']}",
                        value=bool(row["active"]),
                        key=f"access_active_{idx}",
                        label_visibility="collapsed",
                    )
        if st.button("Simpan perubahan pengguna"):
            new = users.copy()
            new["role"] = ed["role"].map(ROLE_FROM_LABEL).values
            new["active"] = ed["active"].values
            mine = new[new["email"] == me["email"]].iloc[0]
            if mine["role"] != "admin" or not mine["active"]:
                st.error("Anda tidak bisa mencabut peran admin atau menonaktifkan akun Anda sendiri.")
            elif (new["role"] == "admin").sum() == 0:
                st.error("Harus ada minimal satu admin.")
            else:
                store.write("users", new)
                st.toast("Perubahan disimpan")
                st.rerun()

    with ui.card():
        pend = store.read("pending")
        a, b = st.columns([3, 1], vertical_alignment="center")
        a.subheader("Permintaan akses")
        b.markdown(
            f"<div style='text-align:right'>{ui.badge(f'{len(pend)} menunggu', 'pink' if len(pend) else 'neutral')}</div>",
            unsafe_allow_html=True,
        )
        st.caption("Akun Google yang sudah masuk tetapi belum punya peran.")
        if pend.empty:
            st.markdown(
                f"<div class='cart-empty'>{ui.icon('check', 28)}<span>Tidak ada permintaan yang menunggu.</span></div>",
                unsafe_allow_html=True,
            )
        for i, r in pend.iterrows():
            c = st.columns([2.6, 1.3, 0.9, 0.8], vertical_alignment="center")
            c[0].markdown(
                f"<div style='display:flex;align-items:center;gap:10px'>"
                f"<span style='width:36px;height:36px;border-radius:50%;background:var(--surface2);display:grid;place-items:center;color:var(--ink)'>{ui.icon('user', 18)}</span>"
                f"<div><b>{ui.esc(r['email'])}</b><div style='font-size:12px;color:var(--ink3)'>Meminta hak akses</div></div></div>",
                unsafe_allow_html=True,
            )
            role = c[1].selectbox("Peran", list(ROLES.values()), key=f"pr{i}", label_visibility="collapsed")
            if c[2].button("Setujui", key=f"ap{i}", type="primary", use_container_width=True):
                name = r["email"].split("@")[0].replace(".", " ").replace("_", " ").title()
                store.append(
                    "users",
                    dict(
                        email=r["email"],
                        username=r["email"].split("@")[0].lower(),
                        name=name,
                        role=ROLE_FROM_LABEL[role],
                        active=True,
                        pw_hash="",
                    ),
                )
                store.write("pending", pend.drop(i))
                st.toast(f"Akses diberikan sebagai {role}")
                st.rerun()
            if c[3].button("Tolak", key=f"rj{i}", use_container_width=True):
                store.write("pending", pend.drop(i))
                st.rerun()

    with ui.card():
        st.markdown("<h3 style='margin:0 0 12px'>Apa yang bisa dibuka tiap peran</h3>", unsafe_allow_html=True)
        perms = [
            ("Dashboard dan pendapatan", 1, 0, 0),
            ("Rekomendasi bisnis", 1, 0, 0),
            ("Hak akses user", 1, 0, 0),
            ("Kasir (POS)", 0, 1, 0),
            ("Inventori", 0, 0, 1),
        ]
        yes = f'<span class="badge ok">{ui.icon("check", 13)} Ya</span>'
        no = '<span class="faint">Tidak</span>'
        rows_html = "".join(
            f"<tr><td>{p[0]}</td><td>{yes if p[1] else no}</td><td>{yes if p[2] else no}</td><td>{yes if p[3] else no}</td></tr>"
            for p in perms
        )
        st.markdown(
            f'<div class="sx-scrollx"><table class="sx-tbl">'
            f'<thead><tr><th>Halaman</th><th>Admin</th><th>Kasir</th><th>Admin Gudang</th></tr></thead>'
            f'<tbody>{rows_html}</tbody></table></div>',
            unsafe_allow_html=True,
        )


@st.dialog("Tambah pengguna")
def add_user():
    store = get_store()
    with st.form("add_user", border=False):
        name = st.text_input("Nama")
        email = st.text_input("Email Google", placeholder="nama@gmail.com")
        username = st.text_input("Username (untuk login kata sandi)")
        pw = st.text_input("Kata sandi awal", type="password", help="Kosongkan jika pengguna hanya masuk dengan Google.")
        role = st.selectbox("Peran", list(ROLES.values()), index=1)
        ok = st.form_submit_button("Buat akun", type="primary", use_container_width=True)
    if ok:
        users = store.read("users")
        if not name.strip() or "@" not in email:
            st.error("Isi nama dan email yang valid.")
        elif email.lower() in set(users["email"].str.lower()) or (username and username.lower() in set(users["username"].str.lower())):
            st.error("Email atau username sudah dipakai.")
        elif username and not pw:
            st.error("Isi kata sandi awal untuk akun dengan username.")
        else:
            store.append(
                "users",
                dict(
                    email=email.strip().lower(),
                    username=username.strip().lower(),
                    name=name.strip(),
                    role=ROLE_FROM_LABEL[role],
                    active=True,
                    pw_hash=hash_password(pw) if pw else "",
                ),
            )
            st.toast("Akun dibuat")
            st.rerun()
