"""Tema dan komponen tampilan: krem 60%, hijau hutan 30%, merah muda 10% + Dark Mode (persis prototipe HTML)."""
from __future__ import annotations

import html

import streamlit as st

LOGO = (
    '<svg width="{s}" height="{h}" viewBox="0 0 32 28" fill="none" aria-hidden="true">'
    '<circle cx="11" cy="14" r="8" stroke="currentColor" stroke-width="2.6"/>'
    '<circle cx="21" cy="14" r="8" stroke="currentColor" stroke-width="2.6"/>'
    '<circle cx="16" cy="14" r="2.7" fill="#FF2E88"/></svg>'
)

ICONS = {
    "dash": '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M7 15l4-5 3 3 5-7"/>',
    "idea": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 3-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14.5c2.2.6 3.5 2.4 3.5 5.5"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.7 12.4a1 1 0 0 0 1 .8h8.6a1 1 0 0 0 1-.8L20 7H6"/>',
    "cash": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 10v4M18 10v4"/>',
    "receipt": '<path d="M5 3h14v18l-3-2-2 2-2-2-2 2-2-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "bag": '<path d="M5 8h14l-1 13H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "alert": '<path d="M12 3l10 18H2L12 3z"/><path d="M12 10v5M12 18h.01"/>',
    "cup": '<path d="M4 8h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V8z"/><path d="M17 9h2a2 2 0 0 1 0 4h-2M7 21h8"/>',
    "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    "flag": '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    "box": '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8M12 13v8"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "check": '<path d="M4 12l5 5L20 6"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/>',
    "moon": '<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
}

CAT_STYLE = {
    "Dapur": ("cup", "#DDEBDD", "#1C4630", "c1"),
    "Dekorasi": ("heart", "#FFDCEB", "#C4175F", "c2"),
    "Tas": ("bag", "#FFE7B0", "#7A5200", "c3"),
    "Lainnya": ("box", "#E6E2F4", "#3D3470", "c4"),
}


def is_dark() -> bool:
    return st.session_state.get("theme", "light") == "dark"


def toggle_theme():
    st.session_state["theme"] = "light" if is_dark() else "dark"


def palette() -> dict[str, str]:
    if is_dark():
        return {
            "bg": "#0E1A13",
            "surface": "#15251B",
            "surface2": "#1E3427",
            "line": "#294232",
            "ink": "#F6EBCB",
            "ink2": "#CBC6A9",
            "ink3": "#93A092",
            "primary": "#3F9468",
            "primary2": "#4FA77A",
            "on_primary": "#07130C",
            "side": "#0A130E",
            "on_side": "#F6EBCB",
            "on_side2": "#93A092",
            "side_line": "#1E3427",
            "pink": "#FF4A9A",
            "pink_ink": "#FF7DB8",
            "pink_soft": "#3A1428",
            "on_pink": "#2A0A18",
            "chart2": "#2E6A4A",
            "ok": "#58C48A",
            "ok_soft": "#173A28",
            "warn": "#F0B85A",
            "warn_soft": "#3A2D10",
            "bad": "#FF8A84",
            "bad_soft": "#3F1B19",
            "shadow": "0 1px 2px rgba(0,0,0,.35), 0 8px 24px rgba(0,0,0,.32)",
            "scheme": "dark",
            "tile_c1_bg": "#1E3427",
            "tile_c1_fg": "#F6EBCB",
            "tile_c2_bg": "#3A1428",
            "tile_c2_fg": "#FF7DB8",
            "tile_c3_bg": "#3A2D10",
            "tile_c3_fg": "#F0B85A",
            "tile_c4_bg": "#1E3427",
            "tile_c4_fg": "#F6EBCB",
        }
    return {
        "bg": "#FFF5DA",
        "surface": "#FFFBEF",
        "surface2": "#FBEBC0",
        "line": "#EBDDB2",
        "ink": "#17261D",
        "ink2": "#4A5B50",
        "ink3": "#6F7F74",
        "primary": "#1C4630",
        "primary2": "#2A5C41",
        "on_primary": "#FFF5DA",
        "side": "#1C4630",
        "on_side": "#FFF5DA",
        "on_side2": "#B9CDBE",
        "side_line": "#2F5A43",
        "pink": "#FF2E88",
        "pink_ink": "#C4175F",
        "pink_soft": "#FFDCEB",
        "on_pink": "#2A0A18",
        "chart2": "#8DB89D",
        "ok": "#1F7A4A",
        "ok_soft": "#D8EEDD",
        "warn": "#9A6400",
        "warn_soft": "#FFE7B0",
        "bad": "#B4322F",
        "bad_soft": "#FADAD6",
        "shadow": "0 1px 2px rgba(28,70,48,.06), 0 8px 24px rgba(28,70,48,.08)",
        "scheme": "light",
        "tile_c1_bg": "#DDEBDD",
        "tile_c1_fg": "#1C4630",
        "tile_c2_bg": "#FFDCEB",
        "tile_c2_fg": "#C4175F",
        "tile_c3_bg": "#FFE7B0",
        "tile_c3_fg": "#7A5200",
        "tile_c4_bg": "#E6E2F4",
        "tile_c4_fg": "#3D3470",
    }


def esc(text: object) -> str:
    return html.escape(str(text))


def logo(size: int = 32) -> str:
    return LOGO.format(s=size, h=round(size * 0.875))


def icon(name: str, size: int = 20) -> str:
    return (
        f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{ICONS.get(name, ICONS["box"])}</svg>'
    )


def _build_css(p: dict[str, str]) -> str:
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
:root{{
  --bg:{p['bg']}; --surface:{p['surface']}; --surface2:{p['surface2']}; --line:{p['line']};
  --ink:{p['ink']}; --ink2:{p['ink2']}; --ink3:{p['ink3']};
  --primary:{p['primary']}; --primary2:{p['primary2']}; --on-primary:{p['on_primary']};
  --side:{p['side']}; --on-side:{p['on_side']}; --on-side2:{p['on_side2']}; --side-line:{p['side_line']};
  --pink:{p['pink']}; --pink-ink:{p['pink_ink']}; --pink-soft:{p['pink_soft']}; --on-pink:{p['on_pink']};
  --chart2:{p['chart2']};
  --ok:{p['ok']}; --ok-soft:{p['ok_soft']};
  --warn:{p['warn']}; --warn-soft:{p['warn_soft']};
  --bad:{p['bad']}; --bad-soft:{p['bad_soft']};
  --shadow:{p['shadow']};
  --ease:cubic-bezier(.22,.8,.3,1);
  --font-ui:'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif;
  --font-display:'Fraunces',Georgia,'Times New Roman',serif;
  color-scheme:{p['scheme']};
}}

html,body,[class*="css"],.stApp,button,input,textarea,select{{
  font-family:var(--font-ui);
  -webkit-font-smoothing:antialiased;
}}
.stApp,.stApp>div,[data-testid="stAppViewContainer"],[data-testid="stMain"]{{
  background:var(--bg)!important;
  color:var(--ink)!important;
}}
h1,h2,h3,.disp,[data-testid="stMetricValue"]{{
  font-family:var(--font-display)!important;
  font-weight:600!important;
  letter-spacing:-.01em;
  color:var(--ink)!important;
}}
h1{{font-size:1.75rem!important;line-height:1.18!important;margin:0!important;padding:0!important}}
h2,h3{{font-size:1rem!important;font-family:var(--font-ui)!important;font-weight:700!important;margin:0!important;padding:0!important;line-height:1.3!important}}
p,span,label,div{{color:inherit}}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{{color:var(--ink3)!important;margin-top:.15rem!important}}
[data-testid="stHeaderActionElements"],h1 a,h2 a,h3 a{{display:none!important}}
.ic{{flex:none;display:inline-block;vertical-align:middle}}
.num{{font-variant-numeric:tabular-nums}}
hr{{border-color:var(--line)!important}}

/* rapikan spasi bawaan Streamlit & hilangkan efek abu-abu/fade saat rerun */
header[data-testid="stHeader"]{{background:transparent!important;height:2.2rem!important}}
footer,[data-testid="stDecoration"],[data-testid="stStatusWidget"]{{display:none!important}}
[data-stale="true"],
[data-testid="stAppViewContainer"][data-stale="true"],
[data-testid="stElementContainer"][data-stale="true"],
.element-container[data-stale="true"],
[data-testid="stMain"] [data-stale="true"]{{
  opacity:1!important;
  filter:none!important;
  transition:none!important;
}}
.qris-box{{
  width:236px;
  height:236px;
  margin:8px auto 10px;
  background:#ffffff;
  padding:14px;
  border-radius:20px;
  box-shadow:var(--shadow);
  display:flex;
  align-items:center;
  justify-content:center;
  box-sizing:border-box;
}}
.qris-box svg,.qris-box img{{
  width:100%!important;
  height:100%!important;
  display:block!important;
  object-fit:contain!important;
  margin:0 auto!important;
  border-radius:8px;
}}
.block-container{{padding:1.15rem 1.75rem 3rem!important;max-width:1320px!important}}
[data-testid="stVerticalBlock"]{{gap:1rem}}
[class*="st-key-card-"] [data-testid="stVerticalBlock"]{{gap:0.65rem!important}}
[data-testid="stElementContainer"]{{margin-bottom:0!important}}
html{{scroll-behavior:auto;background:var(--bg)}}
body{{background:var(--bg)}}

/* ---------- sidebar: panel hijau mengambang ---------- */
section[data-testid="stSidebar"]{{
  background:transparent!important;
  border:0!important;
  padding:16px 0 16px 16px!important;
  width:260px!important;
  min-width:260px!important;
  max-width:260px!important;
  transition:none!important;
}}
section[data-testid="stSidebar"][data-collapsed="true"]{{
  padding:0!important;
  width:0!important;
  min-width:0!important;
  max-width:0!important;
}}
[data-testid="stAppViewContainer"]:has(section[data-testid="stSidebar"][data-collapsed="true"]) .block-container{{
  max-width:none!important;
}}
section[data-testid="stSidebar"]>div[data-testid="stSidebarContent"]{{
  background:var(--side)!important;
  border-radius:28px!important;
  height:calc(100vh - 32px)!important;
  box-shadow:var(--shadow)!important;
  padding:10px 10px 14px!important;
  border:1px solid var(--side-line)!important;
  transition:none!important;
  display:flex!important;
  flex-direction:column!important;
}}
button[aria-label="Expand sidebar"],button[aria-label="Collapse sidebar"]{{
  background:var(--side-line)!important;
  border:1px solid var(--side-line)!important;
  color:var(--on-side)!important;
  opacity:1!important;
}}
button[aria-label="Expand sidebar"] *,button[aria-label="Collapse sidebar"] *{{
  color:var(--on-side)!important;
  fill:var(--on-side)!important;
  opacity:1!important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"]{{padding:10px 10px 6px!important}}
section[data-testid="stSidebar"] [data-testid="stLogo"]{{height:34px!important}}
[data-testid="stHeaderLogoContainer"]{{
  background:var(--side)!important;
  border-radius:12px!important;
  padding:4px 8px!important;
}}
section[data-testid="stSidebar"] *{{color:var(--on-side)}}
section[data-testid="stSidebar"] [data-testid="stSidebarNav"]{{padding-top:6px!important}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]{{
  border-radius:14px!important;
  min-height:46px!important;
  margin:3px 4px!important;
  padding:0 14px!important;
  transition:background 220ms var(--ease),transform 200ms var(--ease)!important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] span{{
  color:var(--on-side2)!important;
  font-weight:600!important;
  font-size:.92rem!important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover{{
  background:var(--side-line)!important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover span{{
  color:var(--on-side)!important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:active{{transform:scale(.97)}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]{{
  background:var(--on-side)!important;
  box-shadow:0 2px 8px rgba(0,0,0,.14);
}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] *{{
  color:var(--side)!important;
  font-weight:700!important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"]{{
  color:{'#C4175F' if not is_dark() else '#FF4A9A'}!important;
}}
section[data-testid="stSidebar"] .stButton>button,
section[data-testid="stSidebar"] .stButton>button[kind="secondary"],
section[data-testid="stSidebar"] .stButton>button[kind="primary"]{{
  background:var(--side-line)!important;
  color:var(--on-side)!important;
  border:0!important;
  border-radius:12px!important;
  min-height:40px!important;
  font-weight:600!important;
  font-size:.86rem!important;
  box-shadow:none!important;
}}
section[data-testid="stSidebar"] .stButton>button *,
section[data-testid="stSidebar"] .stButton>button[kind="secondary"] *,
section[data-testid="stSidebar"] .stButton>button[kind="primary"] *{{
  color:var(--on-side)!important;
}}
section[data-testid="stSidebar"] .stButton>button svg{{
  color:var(--on-side)!important;
  fill:var(--on-side)!important;
}}
section[data-testid="stSidebar"] .stButton>button:hover,
section[data-testid="stSidebar"] .stButton>button[kind="secondary"]:hover{{
  background:{'#163826' if not is_dark() else '#294232'}!important;
  color:var(--on-side)!important;
}}
.st-key-access_add_user{{
  width:100%!important;
}}
.st-key-access_add_user [data-testid="stButton"]{{
  display:flex!important;
  justify-content:flex-end!important;
  width:100%!important;
}}
.st-key-access_add_user button{{
  width:190px!important;
  max-width:100%;
}}
.st-key-access-users-table{{
  background:var(--surface)!important;
  border:1px solid var(--line)!important;
  border-radius:14px!important;
  overflow:hidden;
}}
.st-key-access-users-table [data-testid="stHorizontalBlock"]{{
  align-items:stretch!important;
  gap:0!important;
}}
.st-key-access-users-table [data-testid="stColumn"]{{
  min-width:0!important;
  padding:5px 9px!important;
}}
.st-key-access-users-table [data-testid="stHorizontalBlock"]>[data-testid="stColumn"]+[data-testid="stColumn"]{{
  border-left:1px solid var(--line);
}}
.st-key-access-users-header [data-testid="stColumn"]{{padding:9px!important}}
.st-key-access-users-header [data-testid="stHorizontalBlock"],
.st-key-access-users-header [data-testid="stColumn"]{{
  min-height:40px!important;
}}
.st-key-access-users-table [role="group"]{{
  background:var(--surface)!important;
  border:1px solid var(--line)!important;
  border-radius:10px!important;
  height:36px!important;
  min-height:36px!important;
}}
.st-key-access-users-table [role="combobox"]{{
  background:transparent!important;
  color:var(--ink)!important;
  caret-color:var(--ink)!important;
  height:34px!important;
}}
.st-key-access-users-table [role="group"] button{{
  background:transparent!important;
  color:var(--ink2)!important;
}}
.st-key-access-users-table [role="group"] svg{{
  color:var(--ink2)!important;
  fill:var(--ink2)!important;
}}
.st-key-access-users-table [data-testid="stCheckbox"]{{
  display:flex!important;
  justify-content:center!important;
}}
.st-key-access-users-header{{
  background:var(--surface2)!important;
  border-bottom:1px solid var(--line)!important;
}}
[class*="st-key-access-users-row-"]{{
  border-bottom:1px solid var(--line)!important;
}}
[class*="st-key-access-users-row-"]:hover{{
  background:var(--surface2)!important;
}}
.access-table-heading{{color:var(--ink2);font-size:.72rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase}}
.access-table-cell{{color:var(--ink);font-size:.84rem;overflow-wrap:anywhere}}
.me-card{{
  background:var(--side-line);
  border-radius:18px;
  padding:13px 14px;
  margin:10px 2px 6px;
  display:flex;
  gap:12px;
  align-items:center;
}}
.me-card .av{{
  width:40px;height:40px;border-radius:50%;
  background:var(--pink);color:var(--on-pink)!important;
  display:grid;place-items:center;font-weight:700;flex:none;
}}
.me-card b{{display:block;line-height:1.2;font-size:.9rem;color:var(--on-side)!important}}
.me-card span.r{{font-size:.76rem;color:var(--on-side2)!important}}

/* ---------- halaman login (split card menyatu) ---------- */
.st-key-login-shell{{
  background:var(--surface)!important;
  border-radius:32px!important;
  box-shadow:var(--shadow)!important;
  overflow:hidden!important;
  padding:0!important;
  margin:0.5rem auto 0!important;
  max-width:1060px!important;
  border:1px solid var(--line)!important;
}}
.st-key-login-shell [data-testid="stHorizontalBlock"]{{gap:0!important;align-items:stretch!important}}
.st-key-login-shell [data-testid="stColumn"]:first-child{{
  background:var(--side)!important;
  padding:0!important;
}}
.st-key-login-shell [data-testid="stColumn"]:last-child{{
  background:var(--surface)!important;
  padding:44px 52px!important;
  display:flex;
  flex-direction:column;
  justify-content:center;
}}
.login-art{{
  background:var(--side);
  color:var(--on-side);
  min-height:520px;
  height:100%;
  padding:44px;
  display:flex;
  flex-direction:column;
  justify-content:space-between;
  position:relative;
  overflow:hidden;
}}
.login-art .rings{{position:absolute;right:-120px;bottom:-120px;width:440px;height:440px;opacity:.14;color:var(--on-side)}}
.login-art h1{{color:var(--on-side)!important;font-size:2.35rem!important;line-height:1.1!important;max-width:11em;position:relative;margin:0 0 14px!important}}
.login-art p{{color:var(--on-side2)!important;max-width:26em;position:relative;font-size:.95rem;margin:0}}
.brand{{display:inline-flex;align-items:center;gap:10px;font-family:var(--font-display);font-weight:600;font-size:1.45rem;color:var(--on-side)}}
.brand small{{display:block;font-family:var(--font-ui);font-weight:500;font-size:.7rem;opacity:.72;letter-spacing:.02em;margin-top:-2px}}
.login-sep{{display:flex;align-items:center;gap:12px;color:var(--ink3);font-size:12px;margin:8px 0 4px}}
.login-sep::before,.login-sep::after{{content:"";height:1px;background:var(--line);flex:1}}
.noacc{{
  background:var(--surface);
  border:1px solid var(--line);
  border-radius:24px;
  box-shadow:var(--shadow);
  padding:40px 32px 28px;
  text-align:center;
  max-width:460px;
  margin:6vh auto 0;
}}
.lockbox{{
  width:72px;height:72px;border-radius:24px;
  background:var(--pink-soft);color:var(--pink-ink);
  display:grid;place-items:center;margin:0 auto 16px;
}}

/* ---------- kartu ---------- */
[class*="st-key-card-"],.sx-card{{
  background:var(--surface)!important;
  border:1px solid var(--line)!important;
  border-radius:20px!important;
  box-shadow:var(--shadow)!important;
  position:relative;
  overflow:hidden;
  box-sizing:border-box!important;
  transition:box-shadow 180ms var(--ease),border-color 180ms var(--ease);
}}
[class*="st-key-card-"]{{padding:18px 20px!important;margin:0!important}}
.sx-card{{padding:18px 20px;margin:0 0 4px 0}}
[class*="st-key-card-"]::after,.sx-card::after{{
  content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;
  transition:opacity 220ms var(--ease);
  background:radial-gradient(240px circle at var(--mx,50%) var(--my,50%),rgba(255,46,136,.08),transparent 65%);
}}
[class*="st-key-card-"]:hover::after,.sx-card:hover::after{{opacity:1}}
.motion-reveal{{
  opacity:0;
  transform:translateY(14px);
  transition:opacity 560ms var(--ease),transform 560ms var(--ease);
}}
.motion-reveal.motion-visible{{opacity:1;transform:translateY(0)}}
.motion-page-enter{{animation:selaras-page-enter 680ms cubic-bezier(.16,1,.3,1) both}}
@keyframes selaras-page-enter{{
  from{{opacity:0;transform:translate3d(18px,3px,0);filter:blur(2px)}}
  to{{opacity:1;transform:translate3d(0,0,0);filter:blur(0)}}
}}
.st-key-payment-success{{animation:selaras-payment-card-in 420ms var(--ease) both}}
@keyframes selaras-payment-card-in{{
  from{{opacity:0;transform:scale(.97) translateY(8px)}}
  to{{opacity:1;transform:scale(1) translateY(0)}}
}}
@keyframes selaras-payment-old{{
  from{{opacity:1;transform:scale(1)}}
  to{{opacity:0;transform:scale(.985)}}
}}
@keyframes selaras-payment-new{{
  from{{opacity:0;transform:scale(.985)}}
  to{{opacity:1;transform:scale(1)}}
}}
@keyframes selaras-circle-reveal{{
  from{{clip-path:circle(0 at var(--selaras-origin-x) var(--selaras-origin-y))}}
  to{{clip-path:circle(150vmax at var(--selaras-origin-x) var(--selaras-origin-y))}}
}}
::view-transition-old(root){{animation:none!important;z-index:1}}
::view-transition-new(root){{animation:none;z-index:2}}
html.selaras-action-transition::view-transition-new(root){{
  animation:selaras-circle-reveal 820ms cubic-bezier(.4,0,.2,1) both;
}}
html.selaras-payment-transition::view-transition-old(root){{
  animation:selaras-payment-old 420ms var(--ease) both!important;
}}
html.selaras-payment-transition::view-transition-new(root){{
  animation:selaras-payment-new 420ms var(--ease) both;
}}
[class*="st-key-card-bundle-"]{{
  border:0!important;
  box-shadow:inset 0 0 0 2px var(--pink),var(--shadow)!important;
  padding:16px!important;
}}
.st-key-card-cart{{position:sticky;top:3rem}}
div[data-testid="stColumn"]:has(.st-key-card-cart){{align-self:flex-start}}
.st-key-card-chart-l,.st-key-card-chart-r{{min-height:376px!important}}
.st-key-card-dash-b1,.st-key-card-dash-b2{{min-height:305px!important}}

/* kartu khusus */
.sx-tip{{
  background:var(--pink-soft)!important;
  border:1px solid var(--pink-soft)!important;
  border-radius:20px;
  padding:16px 20px;
  box-shadow:var(--shadow);
}}
.sx-tip .overline{{color:var(--pink-ink)!important;margin-bottom:4px;display:block}}
.sx-tip p{{margin:4px 0 0;color:var(--ink);font-size:.92rem}}
.st-key-card-cta{{
  background:{'#1C4630' if not is_dark() else '#15251B'}!important;
  border:1px solid {'#1C4630' if not is_dark() else '#294232'}!important;
  padding:22px 24px!important;
}}
.st-key-card-cta .cta-title{{color:{'#FFF5DA' if not is_dark() else '#F6EBCB'}!important;font-family:var(--font-display);font-size:1.35rem;font-weight:600;margin-bottom:4px}}
.st-key-card-cta .cta-sub{{color:{'#B9CDBE' if not is_dark() else '#CBC6A9'}!important;margin:0;font-size:.94rem}}
.st-key-card-cta [data-testid="stPageLink-NavLink"]{{
  background:var(--pink)!important;
  color:var(--on-pink)!important;
  border-radius:999px!important;
  min-height:44px!important;
  padding:0 20px!important;
  font-weight:700!important;
  justify-content:center!important;
  transition:transform 220ms var(--ease),box-shadow 220ms var(--ease)!important;
}}
.st-key-card-cta [data-testid="stPageLink-NavLink"] *{{color:var(--on-pink)!important;font-weight:700!important;fill:var(--on-pink)!important}}
.st-key-card-cta [data-testid="stPageLink-NavLink"]:hover{{
  box-shadow:0 6px 20px rgba(255,46,136,.4)!important;
  transform:translateY(-1px);
}}

/* ---------- stat cards ---------- */
.sx-stat{{display:flex;flex-direction:column;justify-content:flex-start;gap:8px;min-height:118px;box-sizing:border-box}}
.sx-stat .l{{font-size:13px;color:var(--ink2);display:flex;align-items:center;gap:8px;font-weight:500;line-height:1.2}}
.sx-stat .v{{font-family:var(--font-display);font-weight:600;font-size:26px;line-height:1.15;font-variant-numeric:tabular-nums;color:var(--ink)}}

/* ---------- strip paket bundling di POS ---------- */
.st-key-bundle-strip{{
  flex-direction:row!important;
  flex-wrap:nowrap!important;
  overflow-x:auto;
  scroll-snap-type:x mandatory;
  gap:14px!important;
  padding:4px 2px 12px!important;
  scrollbar-width:thin;
  align-items:stretch!important;
}}
.st-key-bundle-strip>*{{
  flex:0 0 min(268px,82%)!important;
  width:min(268px,82%)!important;
  scroll-snap-align:start;
}}

/* ---------- alert, toast, notification ---------- */
[data-testid="stAlert"],
[data-testid="stNotification"]{{
  border-radius:14px!important;
  border:1px solid var(--line)!important;
}}
[data-testid="stToast"]{{
  background:var(--ink)!important;
  color:var(--bg)!important;
  border-radius:999px!important;
  box-shadow:var(--shadow)!important;
}}
[data-testid="stToast"] *{{color:var(--bg)!important}}

/* ---------- tombol ---------- */
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{{
  border-radius:999px!important;
  font-weight:600!important;
  min-height:40px!important;
  padding:0 16px!important;
  transition:background 180ms var(--ease),box-shadow 180ms var(--ease),transform 120ms var(--ease),opacity 180ms!important;
}}
.stButton>button.motion-magnetic{{
  translate:var(--mag-x,0px) var(--mag-y,0px);
  transition:background 180ms var(--ease),box-shadow 180ms var(--ease),transform 120ms var(--ease),opacity 180ms,translate 180ms var(--ease)!important;
}}
.stButton>button:active,.stFormSubmitButton>button:active{{transform:scale(.98)}}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{{
  background:var(--primary)!important;color:var(--on-primary)!important;border:0!important;
}}
.stButton>button[kind="primary"] *,.stFormSubmitButton>button[kind="primary"] *{{color:var(--on-primary)!important}}
.stButton>button[kind="primary"]:hover,.stFormSubmitButton>button[kind="primary"]:hover{{
  background:var(--primary2)!important;box-shadow:0 6px 18px rgba(28,70,48,.28)!important;
}}
.stButton>button[kind="secondary"]{{
  background:var(--surface)!important;border:0!important;
  box-shadow:inset 0 0 0 1.5px var(--line)!important;color:var(--ink)!important;
}}
.stButton>button[kind="secondary"] *{{color:var(--ink)!important}}
.stButton>button[kind="secondary"]:hover{{background:var(--surface2)!important}}
[class*="st-key-card-bundle-"] .stButton>button[kind="primary"]{{
  background:var(--pink)!important;color:var(--on-pink)!important;min-height:36px!important;font-size:.84rem!important;
}}
[class*="st-key-card-bundle-"] .stButton>button[kind="primary"] *{{color:var(--on-pink)!important}}
[class*="st-key-card-bundle-"] .stButton>button[kind="primary"]:hover{{
  box-shadow:0 6px 20px rgba(255,46,136,.4)!important;
}}
.stButton>button:disabled{{opacity:.62!important}}

.st-key-card-cart .stButton>button{{
  min-height:32px!important;padding:0 6px!important;
  background:var(--surface2)!important;box-shadow:none!important;
}}
.st-key-card-cart .stButton>button[kind="primary"]{{
  background:var(--primary)!important;color:var(--on-primary)!important;min-height:42px!important;
}}

/* ---------- input, select, expander, dialog ---------- */
[data-testid="stTextInputRootElement"],
[data-testid="stNumberInputContainer"],
div[data-baseweb="select"]>div,
[data-testid="stTextAreaRootElement"]{{
  background:var(--surface)!important;
  border:1.5px solid var(--line)!important;
  border-radius:14px!important;
  min-height:42px!important;
  color:var(--ink)!important;
  transition:border-color 200ms var(--ease),box-shadow 200ms var(--ease);
}}
[data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stNumberInputContainer"]:focus-within{{
  border-color:var(--primary)!important;
  box-shadow:0 0 0 4px rgba(255,46,136,.16)!important;
}}
[data-testid="stTextInputRootElement"] input,
[data-testid="stNumberInputContainer"] input,
[data-testid="stTextAreaRootElement"] textarea,
div[data-baseweb="select"] span{{
  background:transparent!important;
  color:var(--ink)!important;
}}
[data-testid="stTextInputRootElement"] input:-webkit-autofill,
[data-testid="stTextInputRootElement"] input:-webkit-autofill:hover,
[data-testid="stTextInputRootElement"] input:-webkit-autofill:focus{{
  -webkit-box-shadow:0 0 0 1000px var(--surface) inset!important;
  -webkit-text-fill-color:var(--ink)!important;
  caret-color:var(--ink)!important;
}}
[data-testid="stTextInputRootElement"] button,
[data-testid="stTextInputRootElement"] [data-testid="InputInstructions"],
[data-testid="stNumberInputContainer"] button{{
  color:var(--ink2)!important;
  background:transparent!important;
}}
[data-testid="stTextInputRootElement"] button svg,
[data-testid="stNumberInputContainer"] button svg{{
  color:var(--ink2)!important;
  fill:var(--ink2)!important;
}}
[data-testid="stTextInputRootElement"] button:hover,
[data-testid="stNumberInputContainer"] button:hover{{
  background:var(--surface2)!important;
}}
[data-testid="stTextInputRootElement"] button:hover svg,
[data-testid="stNumberInputContainer"] button:hover svg{{
  color:var(--ink)!important;
  fill:var(--ink)!important;
}}
[data-testid="stTextInputRootElement"] input::placeholder{{color:var(--ink3)!important}}
label[data-testid="stWidgetLabel"] p{{font-weight:600;color:var(--ink2)!important;font-size:.82rem}}
[data-testid="stExpander"]{{
  background:var(--surface2)!important;
  border:1px solid var(--line)!important;
  border-radius:14px!important;
  overflow:hidden;
}}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{{
  color:var(--ink)!important;
  font-weight:600!important;
  font-size:.86rem!important;
}}
[data-testid="stExpander"] summary{{
  background:var(--surface2)!important;
  transition:background-color 180ms var(--ease);
}}
[data-testid="stExpander"] summary:hover{{
  background:var(--surface)!important;
}}
div[data-baseweb="popover"]>div,ul[role="listbox"]{{
  background:var(--surface)!important;
  border:1px solid var(--line)!important;
  color:var(--ink)!important;
}}
li[role="option"]{{color:var(--ink)!important}}
li[role="option"]:hover{{background:var(--surface2)!important}}
.stDialog>div,
[data-testid="stDialog"]>div,
[data-testid="stDialog"]>div>div,
[data-testid="stDialog"] section[role="dialog"],
[data-testid="stDialog"] div[role="dialog"],
section[role="dialog"],
div[role="dialog"]{{
  background:var(--bg)!important;
  background-color:var(--bg)!important;
  color:var(--ink)!important;
  border-color:var(--line)!important;
}}
.stDialog>div,
[data-testid="stDialog"]>div{{
  border:1px solid var(--line)!important;
  border-radius:24px!important;
  box-shadow:var(--shadow)!important;
  overflow:hidden!important;
}}
[data-testid="stDialog"] [data-testid="stDialogHeader"],
[data-testid="stDialog"] header,
section[role="dialog"] header,
div[role="dialog"] header{{
  background:transparent!important;
  color:var(--ink)!important;
  border-bottom:1px solid var(--line)!important;
}}
[data-testid="stDialog"] [data-testid="stDialogHeader"] *,
[data-testid="stDialog"] button[aria-label="Close"],
[data-testid="stDialog"] button[aria-label="Close"] svg,
section[role="dialog"] button[aria-label="Close"] svg{{
  color:var(--ink)!important;
  fill:var(--ink)!important;
}}
section[role="dialog"]>h2{{
  margin:0!important;
  padding:18px 56px 14px 24px!important;
  font-size:1.15rem!important;
  line-height:1.3!important;
}}
section[role="dialog"]>h2 p{{
  margin:0!important;
  font-size:inherit!important;
  line-height:inherit!important;
}}
section[role="dialog"]>button[aria-label="Close"]{{
  top:16px!important;
  right:16px!important;
}}
[data-testid="stDialog"] [role="group"]{{
  background:var(--surface)!important;
  border-color:var(--line)!important;
}}
[data-testid="stDialog"] [role="combobox"]{{
  color:var(--ink)!important;
  caret-color:var(--ink)!important;
}}
[data-testid="stDialog"] [role="group"] button{{
  background:transparent!important;
  color:var(--ink2)!important;
}}
[data-testid="stDialog"] [role="group"] svg{{
  color:var(--ink2)!important;
  fill:var(--ink2)!important;
}}
[data-testid="stDialog"] .disp,
[data-testid="stDialog"] p,
[data-testid="stDialog"] span,
[data-testid="stDialog"] label,
[data-testid="stDialog"] h1,
[data-testid="stDialog"] h2,
[data-testid="stDialog"] h3{{
  color:var(--ink);
}}
[data-testid="stDialog"] .dlg-kem-bad{{color:var(--bad)!important}}
[data-testid="stDialog"] .dlg-kem-ok{{color:var(--ok)!important}}

/* ---------- tab pill (segmented) & chip (pills) ---------- */
div[data-testid="stButtonGroup"]:has(button[data-variant="segmented_control"]){{
  background:var(--surface2);padding:4px;border-radius:999px;display:inline-flex;gap:0;width:fit-content;
}}
button[data-variant="segmented_control"]{{
  border:0!important;border-radius:999px!important;background:transparent!important;
  color:var(--ink2)!important;font-weight:600!important;min-height:34px!important;padding:0 14px!important;
  font-size:.84rem!important;transition:color 240ms var(--ease)!important;
}}
button[data-variant="segmented_control"][aria-checked="true"]{{
  background:var(--primary)!important;color:var(--on-primary)!important;
}}
button[data-variant="segmented_control"][aria-checked="true"] *{{color:var(--on-primary)!important}}
button[data-variant="pills"]{{
  border:0!important;border-radius:999px!important;background:var(--surface)!important;
  box-shadow:inset 0 0 0 1.5px var(--line)!important;color:var(--ink2)!important;
  font-weight:600!important;min-height:36px!important;padding:0 14px!important;font-size:.84rem!important;
  transition:all 220ms var(--ease)!important;
}}
button[data-variant="pills"]:hover{{background:var(--surface2)!important}}
button[data-variant="pills"][aria-checked="true"]{{
  background:var(--primary)!important;color:var(--on-primary)!important;box-shadow:none!important;
}}
button[data-variant="pills"][aria-checked="true"] *{{color:var(--on-primary)!important}}

/* ---------- komponen kecil ---------- */
.badge{{display:inline-flex;align-items:center;gap:5px;height:24px;padding:0 10px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap;width:fit-content}}
.badge.ok{{background:var(--ok-soft);color:var(--ok)}}
.badge.warn{{background:var(--warn-soft);color:var(--warn)}}
.badge.bad{{background:var(--bad-soft);color:var(--bad)}}
.badge.pink{{background:var(--pink-soft);color:var(--pink-ink)}}
.badge.neutral{{background:var(--surface2);color:var(--ink2)}}
.price{{font-family:var(--font-display);font-weight:600;font-size:1.15rem;font-variant-numeric:tabular-nums;color:var(--ink)}}
.strike{{text-decoration:line-through;color:var(--ink3);font-size:.84rem;font-variant-numeric:tabular-nums}}
.stk-ok{{color:var(--ok);font-weight:700;font-size:.78rem}}
.stk-warn{{color:var(--warn);font-weight:700;font-size:.78rem}}
.stk-bad{{color:var(--bad);font-weight:700;font-size:.78rem}}
.overline{{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3)}}

/* produk tile & card */
.tile{{height:80px;border-radius:14px;display:grid;place-items:center;margin-bottom:8px}}
.tile.c1{{background:{p['tile_c1_bg']};color:{p['tile_c1_fg']}}}
.tile.c2{{background:{p['tile_c2_bg']};color:{p['tile_c2_fg']}}}
.tile.c3{{background:{p['tile_c3_bg']};color:{p['tile_c3_fg']}}}
.tile.c4{{background:{p['tile_c4_bg']};color:{p['tile_c4_fg']}}}
.pname{{font-weight:600;font-size:.87rem;line-height:1.3;min-height:2.6em;max-height:2.6em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-bottom:2px;color:var(--ink)}}
.bname{{font-weight:600;font-size:.86rem;line-height:1.3;min-height:2.6em;max-height:2.6em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;color:var(--ink)}}
.pcat{{font-size:.76rem;color:var(--ink3);margin-bottom:2px}}
.prow{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:6px 0 4px;min-height:28px}}

/* rekomendasi bundling card */
.pair{{display:grid;gap:6px;margin:2px 0 6px}}
.pitem{{display:flex;gap:10px;align-items:center;padding:9px 11px;border-radius:13px;background:var(--surface2);font-weight:600;font-size:.84rem;line-height:1.25;color:var(--ink);min-height:50px}}
.pitem .mono{{width:30px;height:30px;border-radius:9px;background:var(--primary);color:var(--on-primary);display:grid;place-items:center;flex:none}}
.plus{{justify-self:center;color:var(--pink-ink);line-height:1}}
.dots{{display:flex;gap:4px;margin:6px 0 6px}}
.dots i{{flex:1;height:8px;border-radius:99px;background:var(--line);display:block}}
.dots i.f{{background:var(--pink)}}
.bprice-row{{display:flex;flex-direction:column;align-items:flex-start;gap:6px;min-height:60px;margin:2px 0}}
.bprice-main{{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;line-height:1.15}}
.rec-desc{{margin:0;font-size:.86rem;line-height:1.4;min-height:4.2em;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}

/* list & progress bar */
.sx-list{{display:grid;gap:2px}}
.sx-row{{display:flex;align-items:center;gap:12px;padding:9px 0;border-bottom:1px solid var(--line)}}
.sx-row:last-child{{border-bottom:0;padding-bottom:2px}}
.sx-row .grow{{flex:1;min-width:0}}
.sx-row .t{{font-weight:600;font-size:.9rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--ink)}}
.sx-row .s{{font-size:12px;color:var(--ink3)}}
.sx-hbar{{height:6px;border-radius:99px;background:var(--surface2);overflow:hidden;margin-top:6px}}
.sx-hbar i{{display:block;height:100%;border-radius:99px;background:var(--primary)}}

/* donut */
.sx-donut{{display:grid;place-items:center;position:relative;width:min(196px,100%);margin:12px auto 0}}
.sx-donut .mid{{position:absolute;text-align:center}}
.sx-donut .mid .v{{font-family:var(--font-display);font-weight:600;font-size:24px;line-height:1.1;color:var(--ink)}}
.sx-donut .mid .l{{font-size:12px;color:var(--ink3)}}
.sx-legend{{display:flex;gap:16px;font-size:12.5px;color:var(--ink2);flex-wrap:wrap;justify-content:center;margin-top:14px}}
.sx-legend i{{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px}}

/* tabel HTML bersih */
.sx-scrollx{{overflow-x:auto;max-width:100%}}
.sx-tbl{{width:100%;border-collapse:collapse;font-size:.87rem;font-variant-numeric:tabular-nums}}
.sx-tbl th{{font-size:11px;text-transform:uppercase;letter-spacing:.1em;color:var(--ink3);text-align:left;padding:8px 12px;font-weight:700;border-bottom:1px solid var(--line)}}
.sx-tbl td{{padding:10px 12px;border-top:1px solid var(--line);vertical-align:middle;color:var(--ink)}}
.sx-tbl tr:first-child td{{border-top:0}}
.sx-tbl .r{{text-align:right}}
.sx-tbl .muted{{color:var(--ink2)}}
.sx-tbl .faint{{color:var(--ink3)}}

/* keranjang total */
.cart-tot{{display:grid;gap:6px;font-size:.9rem;margin-top:4px;padding-top:10px;border-top:1px solid var(--line)}}
.cart-tot .ln{{display:flex;justify-content:space-between;color:var(--ink2)}}
.cart-tot .ln b{{color:var(--ink)}}
.cart-tot .ln.save span:last-child{{color:var(--ok);font-weight:600}}
.cart-tot .grand{{display:flex;justify-content:space-between;align-items:baseline;padding-top:10px;margin-top:4px;border-top:1px dashed var(--line);font-weight:700;font-size:.95rem;color:var(--ink)}}
.cart-tot .grand span:last-child{{font-family:var(--font-display);font-size:1.6rem;color:var(--ink);font-variant-numeric:tabular-nums}}
.cart-empty{{display:grid;justify-items:center;gap:6px;text-align:center;padding:22px 8px;color:var(--ink3);font-size:.88rem}}
.cart-empty b{{color:var(--ink2)}}

/* receipt */
.receipt{{background:var(--surface2);border-radius:14px;padding:12px 14px;font-variant-numeric:tabular-nums;font-size:.88rem;color:var(--ink)}}
[data-testid="stDataFrame"]{{border-radius:16px;overflow:hidden;border:1px solid var(--line)}}
[data-testid="stDataFrameResizable"]{{border-color:var(--line)!important}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important;translate:none!important}}}}
@media (prefers-reduced-motion:reduce){{::view-transition-new(root){{animation:none!important}}}}
@media (max-width:768px){{
  .block-container{{padding:0.9rem .9rem 4rem!important}}
  .st-key-login-shell [data-testid="stColumn"]:last-child{{padding:28px 24px!important}}
  .login-art{{min-height:220px;padding:28px 24px}}
}}
</style>
"""


def inject(show_sidebar: bool = True):
    css = _build_css(palette())
    if is_dark():
        css += """
<style>
[data-testid="stDataFrame"] .stDataFrameGlideDataEditor canvas{
  filter:invert(1) hue-rotate(180deg);
}
</style>
"""
    if show_sidebar:
        css += """
<style>
header[data-testid="stHeader"]{
  position:fixed!important;
  inset:0 0 auto!important;
  width:100vw!important;
  height:60px!important;
  background:var(--side)!important;
  border-bottom:1px solid var(--side-line)!important;
  z-index:999990!important;
}
[data-testid="stToolbar"]{background:transparent!important}
.block-container{padding:3.75rem 1.75rem 3rem!important}
section[data-testid="stSidebar"]{
  height:100vh!important;
  padding:76px 0 16px 16px!important;
  box-sizing:border-box!important;
}
section[data-testid="stSidebar"]>div[data-testid="stSidebarContent"]{
  height:calc(100vh - 92px)!important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{
  margin-top:auto!important;
  padding-bottom:16px!important;
  flex-shrink:0!important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"]{
  height:0!important;
  min-height:0!important;
  padding:0!important;
  overflow:visible!important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarLogo"]{
  position:fixed!important;
  top:14px!important;
  left:16px!important;
  z-index:999992!important;
  background:var(--side)!important;
  border-radius:8px!important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stSidebarLogo"]{
  display:none!important;
}
[data-testid="stHeaderLogoContainer"]{
  position:fixed!important;
  top:6px!important;
  left:0!important;
  z-index:999992!important;
  padding:4px 0!important;
}
button[aria-label="Expand sidebar"],button[aria-label="Collapse sidebar"]{
  position:fixed!important;
  top:12px!important;
  left:184px!important;
  z-index:999993!important;
  width:36px!important;
  min-width:36px!important;
  height:36px!important;
  padding:0!important;
  display:flex!important;
  align-items:center!important;
  justify-content:center!important;
  border:0!important;
  border-radius:10px!important;
  background:var(--on-side)!important;
  color:var(--side)!important;
  opacity:1!important;
  visibility:visible!important;
}
button[aria-label="Expand sidebar"] *,button[aria-label="Collapse sidebar"] *{
  color:var(--side)!important;
  fill:var(--side)!important;
  opacity:1!important;
  visibility:visible!important;
}
button[aria-label="Expand sidebar"]:hover,button[aria-label="Collapse sidebar"]:hover{
  background:var(--pink)!important;
}
button[aria-label="Expand sidebar"]:focus-visible,button[aria-label="Collapse sidebar"]:focus-visible{
  outline:3px solid var(--pink)!important;
  outline-offset:2px!important;
}
@media(max-width:768px){
  .block-container{padding:3.75rem .9rem 4rem!important}
}
</style>
"""
    else:
        css += (
            "<style>"
            'section[data-testid="stSidebar"],'
            '[data-testid="stSidebarCollapsedControl"],'
            '[data-testid="collapsedControl"]'
            "{display:none!important;}"
            "</style>"
        )
    st.markdown(css, unsafe_allow_html=True)


def login_reveal():
    """Animasi satu kali saat masuk ke semua role (admin, kasir, gudang): lingkaran halus tanpa warna pink."""
    st.markdown(
        """
        <style>
        @keyframes selaras-app-circle {
          0%   { clip-path: circle(10% at 50% 50%); opacity: 0.92; }
          100% { clip-path: circle(150% at 50% 50%); opacity: 1; }
        }
        [data-testid="stAppViewContainer"] {
          animation: selaras-app-circle 580ms cubic-bezier(.16, 1, .3, 1) 40ms both;
          will-change: clip-path;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def badge(text: str, tone: str = "neutral") -> str:
    return f'<span class="badge {tone}">{esc(text)}</span>'


def stock_badge(stock: int, minimum: int) -> str:
    if stock <= 0:
        return badge("Stok habis", "bad")
    return badge(f"Stok {stock}", "warn" if stock <= minimum else "ok")


def stock_label(stock: int, minimum: int) -> str:
    return stock_badge(stock, minimum)


def product_tile(category: str) -> str:
    ic, _, _, cls = CAT_STYLE.get(category, CAT_STYLE["Lainnya"])
    return f'<div class="tile {cls}">{icon(ic, 32)}</div>'


def page_title(text: str, sub: str | None = None):
    st.markdown(f"<h1 style='margin-bottom:.1rem'>{esc(text)}</h1>", unsafe_allow_html=True)
    if sub:
        st.caption(sub)


def stats(items):
    """Kartu ringkasan seperti di prototipe. items: [(label, nilai, ikon, badge_html), ...]"""
    cols = st.columns(len(items), gap="medium")
    for i, (c, (label, value, ic, extra)) in enumerate(zip(cols, items)):
        c.markdown(
            f'<div class="sx-card sx-stat" style="--i:{i}">'
            f'<div class="l">{icon(ic, 18)}{esc(label)}</div>'
            f'<div class="v">{esc(value)}</div>{extra}</div>',
            unsafe_allow_html=True,
        )


def donut_svg(pct_tunai: int, center_value: str, center_label: str = "7 hari") -> str:
    p = palette()
    pct_tunai = max(0, min(100, int(pct_tunai)))
    pct_qris = 100 - pct_tunai
    return (
        f'<div class="sx-donut">'
        f'<svg viewBox="0 0 42 42" width="100%" role="img" aria-label="Tunai {pct_tunai} persen, QRIS {pct_qris} persen">'
        f'<circle cx="21" cy="21" r="15.9155" fill="none" stroke="{p["pink"]}" stroke-width="5"/>'
        f'<circle cx="21" cy="21" r="15.9155" fill="none" stroke="{p["primary"]}" stroke-width="5" '
        f'stroke-dasharray="{pct_tunai} {pct_qris}" transform="rotate(-90 21 21)" stroke-linecap="butt"/>'
        f'</svg>'
        f'<div class="mid"><div class="v">{esc(center_value)}</div><div class="l">{esc(center_label)}</div></div>'
        f'</div>'
        f'<div class="sx-legend">'
        f'<span><i style="background:{p["primary"]}"></i>Tunai {pct_tunai}%</span>'
        f'<span><i style="background:{p["pink"]}"></i>QRIS {pct_qris}%</span>'
        f'</div>'
    )


def card(kind: str = ""):
    """Kartu berbingkai. kind='bundle' garis pink; kind='cart' sticky; kind='cta' hijau hutan."""
    if kind in ("cart", "cta", "chart-l", "chart-r", "dash-b1", "dash-b2"):
        return st.container(border=False, key=f"card-{kind}")
    n = st.session_state.get("_card_n", 0)
    st.session_state["_card_n"] = n + 1
    key = f"card-{kind + '-' if kind else ''}{n}"
    return st.container(border=False, key=key)


def style_chart(ch):
    """Samakan grafik Altair dengan tema aktif (light atau dark)."""
    p = palette()
    return (
        ch.configure(background=p["surface"])
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelFont="Plus Jakarta Sans",
            titleFont="Plus Jakarta Sans",
            labelColor=p["ink3"],
            titleColor=p["ink3"],
            gridColor=p["line"],
            domain=False,
            tickColor=p["line"],
        )
        .configure_legend(labelFont="Plus Jakarta Sans", labelColor=p["ink2"])
    )
