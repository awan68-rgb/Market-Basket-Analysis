"""Tema dan komponen tampilan: krem 60%, hijau hutan 30%, merah muda 10% (sama dengan prototipe HTML)."""
import streamlit as st

LOGO = (
    '<svg width="{s}" height="{h}" viewBox="0 0 32 28" fill="none" aria-hidden="true">'
    '<circle cx="11" cy="14" r="8" stroke="currentColor" stroke-width="2.6"/>'
    '<circle cx="21" cy="14" r="8" stroke="currentColor" stroke-width="2.6"/>'
    '<circle cx="16" cy="14" r="2.7" fill="#FF2E88"/></svg>'
)

# ikon garis (tanpa emoji)
ICONS = {
    "cash": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 10v4M18 10v4"/>',
    "receipt": '<path d="M5 3h14v18l-3-2-2 2-2-2-2 2-2-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "bag": '<path d="M5 8h14l-1 13H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "alert": '<path d="M12 3l10 18H2L12 3z"/><path d="M12 10v5M12 18h.01"/>',
    "cup": '<path d="M4 8h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V8z"/><path d="M17 9h2a2 2 0 0 1 0 4h-2M7 21h8"/>',
    "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    "box": '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8M12 13v8"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M7 15l4-5 3 3 5-7"/>',
}
CAT_STYLE = {  # kategori -> (ikon, warna latar, warna ikon)
    "Dapur": ("cup", "#DDEBDD", "#1C4630"),
    "Dekorasi": ("heart", "#FFDCEB", "#C4175F"),
    "Tas": ("bag", "#FFE7B0", "#7A5200"),
    "Lainnya": ("box", "#E6E2F4", "#3D3470"),
}


def logo(size=32):
    return LOGO.format(s=size, h=round(size * 0.875))


def icon(name: str, size: int = 20) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
:root{--cream:#FFF5DA;--cream2:#FBEBC0;--surface:#FFFBEF;--green:#1C4630;--green2:#2A5C41;--pink:#FF2E88;--pink-ink:#C4175F;--pink-soft:#FFDCEB;
--ink:#17261D;--ink2:#4A5B50;--ink3:#6F7F74;--line:#EBDDB2;--ease:cubic-bezier(.22,.8,.3,1);
--shadow:0 1px 2px rgba(28,70,48,.06),0 8px 24px rgba(28,70,48,.08)}
html,body,[class*="css"],.stApp,button,input,textarea{font-family:'Plus Jakarta Sans',system-ui,sans-serif}
.stApp{background:var(--cream);color:var(--ink)}
h1,h2,h3,[data-testid="stMetricValue"]{font-family:'Fraunces',Georgia,serif!important;font-weight:600!important;letter-spacing:-.01em;color:var(--ink)}
h1{font-size:2rem!important;line-height:1.15!important}
h2,h3{font-size:1.15rem!important}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:2rem;max-width:1280px}
html{scroll-behavior:smooth}

/* ---------- sidebar: panel hijau mengambang ---------- */
section[data-testid="stSidebar"]{background:transparent!important;border:0!important;padding:16px 0 16px 16px}
section[data-testid="stSidebar"]>div[data-testid="stSidebarContent"]{background:var(--green)!important;border-radius:28px;height:calc(100vh - 32px)!important;box-shadow:var(--shadow)}
section[data-testid="stSidebar"] *{color:#FFF5DA}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]{border-radius:14px;min-height:46px;margin:2px 8px;transition:background 220ms var(--ease),transform 200ms var(--ease),color 220ms}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover{background:#2F5A43;transform:translateX(2px)}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:active{transform:scale(.97)}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]{background:#FFF5DA!important}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] *{color:#1C4630!important;font-weight:700}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"]{color:#C4175F!important}
section[data-testid="stSidebar"] .stButton>button{background:#2F5A43;color:#FFF5DA;border:0;box-shadow:none}
section[data-testid="stSidebar"] .stButton>button:hover{background:#3A6B50}
.me-card{background:#2F5A43;border-radius:18px;padding:12px 14px;margin:8px 0;display:flex;gap:12px;align-items:center}
.me-card .av{width:40px;height:40px;border-radius:50%;background:var(--pink);color:#2A0A18!important;display:grid;place-items:center;font-weight:700;flex:none}
.me-card b{display:block;line-height:1.2;font-size:.9rem}.me-card span.r{font-size:.75rem;opacity:.75}

/* ---------- kartu ---------- */
[class*="st-key-card-"],.sx-card{background:var(--surface)!important;border:0!important;border-radius:20px!important;box-shadow:var(--shadow);position:relative;transition:transform 240ms var(--ease),box-shadow 240ms var(--ease);animation:rise 460ms var(--ease) backwards;animation-delay:calc(var(--i,0)*60ms)}
.sx-card{padding:18px;margin-bottom:1rem}
[class*="st-key-card-"]::after,.sx-card::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;transition:opacity 260ms var(--ease);background:radial-gradient(260px circle at var(--mx,50%) var(--my,50%),rgba(255,46,136,.13),transparent 65%)}
[class*="st-key-card-"]:hover::after,.sx-card:hover::after{opacity:1}
[class*="st-key-card-bundle-"]{box-shadow:inset 0 0 0 2px var(--pink),var(--shadow)!important}
.st-key-card-cart{position:sticky;top:4.5rem}
div[data-testid="stColumn"]:has(.st-key-card-cart){align-self:flex-start}
@keyframes rise{from{opacity:0;transform:translateY(16px)}}
div[data-testid="stMetric"]{background:var(--surface);border-radius:20px;padding:16px 18px;box-shadow:var(--shadow);animation:rise 460ms var(--ease) backwards;transition:transform 240ms var(--ease)}
div[data-testid="stMetricLabel"]{color:var(--ink2)}
div[data-testid="stMetricValue"]{font-size:1.8rem}

/* strip paket: geser horizontal dengan snap */
.st-key-bundle-strip{flex-direction:row!important;flex-wrap:nowrap!important;overflow-x:auto;scroll-snap-type:x mandatory;gap:16px!important;padding:4px 2px 14px;scrollbar-width:thin;align-items:stretch!important}
.st-key-bundle-strip>*{flex:0 0 min(290px,82%)!important;width:min(290px,82%)!important;scroll-snap-align:start}

/* ---------- tombol ---------- */
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{--tx:0px;--ty:0px;--s:1;border-radius:999px;font-weight:600;min-height:2.75rem;padding:0 1.25rem;
transform:translate(var(--tx),var(--ty)) scale(var(--s));transition:transform 220ms var(--ease),box-shadow 220ms var(--ease),background 220ms var(--ease),opacity 220ms}
.stButton>button:active,.stFormSubmitButton>button:active{--s:.97}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:var(--green);color:var(--cream);border:0}
.stButton>button[kind="primary"]:hover{background:var(--green2);box-shadow:0 6px 18px rgba(28,70,48,.28)}
.stButton>button[kind="secondary"]{background:var(--surface);border:0;box-shadow:inset 0 0 0 1.5px var(--line);color:var(--ink)}
.stButton>button[kind="secondary"]:hover{background:var(--cream2)}
[class*="st-key-card-bundle-"] .stButton>button[kind="primary"]{background:var(--pink);color:#2A0A18}
[class*="st-key-card-bundle-"] .stButton>button[kind="primary"]:hover{background:var(--pink);box-shadow:0 6px 20px rgba(255,46,136,.4)}
.stButton>button:disabled{opacity:.45}

/* ---------- input ---------- */
[data-testid="stTextInputRootElement"],[data-testid="stNumberInputContainer"],div[data-baseweb="select"]>div,[data-testid="stTextAreaRootElement"]{background:var(--surface)!important;border:1.5px solid var(--line)!important;border-radius:14px!important;min-height:3rem;transition:border-color 200ms var(--ease),box-shadow 200ms var(--ease)}
[data-testid="stTextInputRootElement"]:focus-within,[data-testid="stNumberInputContainer"]:focus-within{border-color:var(--green)!important;box-shadow:0 0 0 4px rgba(255,46,136,.18)}
[data-testid="stTextInputRootElement"] input,[data-testid="stNumberInputContainer"] input{background:transparent!important}
label[data-testid="stWidgetLabel"] p{font-weight:600;color:var(--ink2);font-size:.85rem}

/* ---------- tab pill (segmented) dan chip (pills) ---------- */
div[data-testid="stButtonGroup"]:has(button[data-variant="segmented_control"]){background:var(--cream2);padding:4px;border-radius:999px;display:inline-flex;gap:0;width:fit-content}
button[data-variant="segmented_control"]{border:0!important;border-radius:999px!important;background:transparent!important;color:var(--ink2)!important;font-weight:600;min-height:36px;padding:0 16px;transition:color 240ms var(--ease)}
button[data-variant="segmented_control"][aria-checked="true"]{background:var(--green)!important;color:var(--cream)!important}
button[data-variant="segmented_control"][aria-checked="true"] *{color:var(--cream)!important}
button[data-variant="pills"]{border:0!important;border-radius:999px!important;background:var(--surface)!important;box-shadow:inset 0 0 0 1.5px var(--line);color:var(--ink2)!important;font-weight:600;min-height:38px;padding:0 16px;transition:all 240ms var(--ease)}
button[data-variant="pills"]:hover{background:var(--cream2)!important}
button[data-variant="pills"][aria-checked="true"]{background:var(--green)!important;color:var(--cream)!important;box-shadow:none}
button[data-variant="pills"][aria-checked="true"] *{color:var(--cream)!important}

/* ---------- komponen kecil ---------- */
.badge{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 10px;border-radius:999px;font-size:.75rem;font-weight:600;white-space:nowrap}
.badge.ok{background:#D8EEDD;color:#1F7A4A}.badge.warn{background:#FFE7B0;color:#9A6400}.badge.bad{background:#FADAD6;color:#B4322F}
.badge.pink{background:var(--pink-soft);color:var(--pink-ink)}.badge.neutral{background:var(--cream2);color:var(--ink2)}
.price{font-family:'Fraunces',serif;font-weight:600;font-size:1.25rem;font-variant-numeric:tabular-nums}
.strike{text-decoration:line-through;color:var(--ink3);font-size:.85rem}
.stk-ok{color:#1F7A4A;font-weight:700;font-size:.8rem}.stk-warn{color:#9A6400;font-weight:700;font-size:.8rem}.stk-bad{color:#B4322F;font-weight:700;font-size:.8rem}
.overline{font-size:.7rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3)}
.tile{height:84px;border-radius:14px;display:grid;place-items:center;margin-bottom:10px}
.pname{font-weight:600;line-height:1.3;min-height:2.6em;margin-bottom:2px}
.pcat{font-size:.78rem;color:var(--ink3);margin-bottom:8px}
.prow{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px}
.sx-stat .l{font-size:.85rem;color:var(--ink2);display:flex;align-items:center;gap:8px}
.sx-stat .v{font-family:'Fraunces',serif;font-weight:600;font-size:1.8rem;line-height:1.15;margin:6px 0;font-variant-numeric:tabular-nums}
.brand{display:flex;align-items:center;gap:10px;font-family:'Fraunces',serif;font-weight:600;font-size:1.4rem;color:#FFF5DA}
.brand small{display:block;font-family:'Plus Jakarta Sans',sans-serif;font-weight:500;font-size:.7rem;opacity:.7;margin-top:-2px}
.login-art{background:var(--green);color:var(--cream);border-radius:32px;min-height:560px;padding:44px;position:relative;overflow:hidden;box-shadow:var(--shadow)}
.login-art .rings{position:absolute;right:-120px;bottom:-120px;width:460px;opacity:.14}
.noacc{text-align:center;max-width:460px;margin:8vh auto 0}
.lockbox{width:72px;height:72px;border-radius:24px;background:var(--pink-soft);color:var(--pink-ink);display:grid;place-items:center;margin:0 auto 12px}
.receipt{font-variant-numeric:tabular-nums}
[data-testid="stDataFrame"]{border-radius:16px;overflow:hidden}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media (max-width:640px){.block-container{padding:1rem .8rem 5rem}}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def badge(text, tone="neutral"):
    return f'<span class="badge {tone}">{text}</span>'


def stock_badge(stock: int, minimum: int) -> str:
    if stock <= 0:
        return badge("Stok habis", "bad")
    return badge(f"Stok {stock}", "warn" if stock <= minimum else "ok")


def stock_label(stock: int, minimum: int) -> str:  # tetap ada untuk kompatibilitas
    return stock_badge(stock, minimum)


def product_tile(category: str) -> str:
    ic, bg, fg = CAT_STYLE.get(category, CAT_STYLE["Lainnya"])
    return f'<div class="tile" style="background:{bg};color:{fg}">{icon(ic, 34)}</div>'


def page_title(text: str, sub: str | None = None):
    st.markdown(f"<h1 style='margin-bottom:.2rem'>{text}</h1>", unsafe_allow_html=True)
    if sub:
        st.caption(sub)


def stats(items):
    """Kartu ringkasan seperti di prototipe. items: [(label, nilai, ikon, badge_html), ...]"""
    cols = st.columns(len(items))
    for i, (c, (label, value, ic, extra)) in enumerate(zip(cols, items)):
        c.markdown(f'<div class="sx-card sx-stat" style="--i:{i}"><div class="l">{icon(ic, 18)}{label}</div><div class="v">{value}</div>{extra}</div>',
                   unsafe_allow_html=True)


def card(kind: str = ""):
    """Kartu berbingkai. Diberi key khusus supaya CSS dan efek gerak bisa menargetkannya.
    kind='bundle' memberi garis merah muda; kind='cart' membuatnya menempel saat halaman digulir."""
    n = st.session_state.get("_card_n", 0)
    st.session_state["_card_n"] = n + 1
    key = "card-cart" if kind == "cart" else f"card-{kind + '-' if kind else ''}{n}"
    return st.container(border=True, key=key)


def style_chart(ch):
    """Samakan grafik Altair dengan tema: latar kartu, grid tipis, font Plus Jakarta Sans."""
    return (ch.configure(background="#FFFBEF").configure_view(strokeWidth=0)
            .configure_axis(labelFont="Plus Jakarta Sans", titleFont="Plus Jakarta Sans", labelColor="#6F7F74", titleColor="#6F7F74",
                            gridColor="#EBDDB2", domain=False, tickColor="#EBDDB2")
            .configure_legend(labelFont="Plus Jakarta Sans", labelColor="#4A5B50"))