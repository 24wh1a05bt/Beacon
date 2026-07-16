"""
theme.py
Shared design system for the app: one CSS injection function plus small
HTML component helpers, so every page shares the same bold, gradient-driven
look instead of falling back to default (plain white) Streamlit chrome.

Design language ("Beacon"): a sales-ops control tower. Indigo→violet
gradients carry the brand, amber is reserved for the beacon mark and
urgent attention states, and semantic Hot/Nurture/Disqualified colors
get full-strength tinted cards so status is legible at a glance.
"""

import html as _html
import re as _re

import streamlit as st


def _clean_html(s: str) -> str:
    """Collapse a (possibly indented, multi-line) HTML string into one line.

    Streamlit's markdown renderer follows CommonMark: any line indented 4+
    spaces is an "indented code block", and a blank (or whitespace-only)
    line ends an HTML block early. Python's own code indentation inside
    triple-quoted f-strings triggers both of these by accident, causing
    the HTML to render as literal text instead of markup. Stripping every
    line and joining with no separator sidesteps both rules entirely.
    """
    return "".join(line.strip() for line in s.strip().splitlines())

COLORS = {
    "ink": "#1E2233",
    "ink_muted": "#6B7280",
    "cloud": "#F5F5FB",
    "paper": "#FFFFFF",
    "border": "#E4E4F0",
    "primary": "#4F46E5",
    "primary_dark": "#3730A3",
    "primary_light": "#7C6CF6",
    "primary_soft": "#EEF0FE",
    "violet": "#8B5CF6",
    "beacon": "#F59E0B",
    "beacon_soft": "#FEF3E2",
    "hot": "#DC2626",
    "hot_soft": "#FDECEC",
    "nurture": "#D97706",
    "nurture_soft": "#FEF3E2",
    "disqualified": "#6B7280",
    "disqualified_soft": "#F1F1F5",
    "unscored": "#2563EB",
    "unscored_soft": "#EBF1FE",
    "success": "#059669",
    "success_soft": "#E7F6EF",
}

GRADIENT_HERO = "linear-gradient(120deg, #4F46E5 0%, #7C3AED 55%, #9333EA 100%)"
GRADIENT_SIDEBAR = "linear-gradient(200deg, #1E2233 0%, #241B3D 60%, #2B1E4A 100%)"
GRADIENT_BTN = "linear-gradient(120deg, #4F46E5 0%, #7C3AED 100%)"
GRADIENT_BTN_HOVER = "linear-gradient(120deg, #4338CA 0%, #6D28D9 100%)"

CLASS_STYLE = {
    "Hot": ("hot", "🔴"),
    "Nurture": ("nurture", "🟡"),
    "Disqualified": ("disqualified", "⚪"),
    "Unscored": ("unscored", "🔵"),
}

STATUS_STYLE = {
    "Pending Review": ("nurture", "⏳"),
    "Approved": ("success", "✅"),
    "Rejected": ("hot", "✕"),
    "Sent": ("unscored", "📤"),
    "Archived": ("disqualified", "🗄"),
    "New": ("unscored", "🆕"),
    "Scored": ("success", "✓"),
    "Enriched": ("primary", "🧬"),
}


def inject_css():
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700;800&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, sans-serif;
        }}

        #MainMenu, footer, header[data-testid="stHeader"] {{ background: transparent; }}

        .stApp {{
            background:
                radial-gradient(circle at 8% 0%, rgba(79,70,229,0.10) 0%, rgba(79,70,229,0) 42%),
                radial-gradient(circle at 100% 12%, rgba(245,158,11,0.09) 0%, rgba(245,158,11,0) 38%),
                radial-gradient(circle at 50% 100%, rgba(139,92,246,0.07) 0%, rgba(139,92,246,0) 45%),
                {COLORS['cloud']};
        }}

        h1, h2, h3 {{
            font-family: 'Space Grotesk', 'Inter', sans-serif !important;
            color: {COLORS['ink']} !important;
            letter-spacing: -0.01em;
            font-weight: 700 !important;
        }}

        div[data-testid="stMetric"] {{
            background: linear-gradient(160deg, #FFFFFF 0%, {COLORS['primary_soft']} 130%);
            border: 1px solid {COLORS['border']};
            border-top: 3px solid {COLORS['primary']};
            border-radius: 14px;
            padding: 14px 18px;
            box-shadow: 0 4px 14px rgba(79,70,229,0.09);
        }}
        div[data-testid="stMetricValue"] {{
            font-family: 'JetBrains Mono', monospace;
            color: {COLORS['ink']};
            font-weight: 700;
        }}

        /* ---------------- Sidebar ---------------- */
        section[data-testid="stSidebar"] {{
            background: {GRADIENT_SIDEBAR};
            border-right: 1px solid rgba(255,255,255,0.06);
        }}
        section[data-testid="stSidebar"] * {{ color: #F0F0FA !important; }}
        section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {{
            border-radius: 10px;
            margin-bottom: 3px;
            border-left: 3px solid transparent;
            transition: all 0.15s ease;
        }}
        section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover {{
            background: rgba(255,255,255,0.10);
            border-left: 3px solid {COLORS['beacon']};
        }}
        section[data-testid="stSidebar"] div[data-testid="stButton"] > button {{
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.18);
            color: #F0F0FA;
        }}
        section[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {{
            background: rgba(255,255,255,0.16);
            border-color: {COLORS['beacon']};
        }}
        section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,0.14); }}

        /* ---------------- Buttons ---------------- */
        .stButton > button, .stFormSubmitButton > button {{
            border-radius: 10px;
            font-weight: 700;
            border: 1.5px solid {COLORS['border']};
            transition: all 0.15s ease;
        }}
        .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {{
            background: {GRADIENT_BTN};
            border: none;
            color: white;
            box-shadow: 0 4px 14px rgba(79,70,229,0.35);
        }}
        .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {{
            background: {GRADIENT_BTN_HOVER};
            box-shadow: 0 6px 18px rgba(79,70,229,0.45);
            transform: translateY(-1px);
        }}
        .stButton > button[kind="secondary"]:hover {{
            border-color: {COLORS['primary']};
            color: {COLORS['primary']};
        }}

        div[data-testid="stTabs"] button[role="tab"] {{
            font-weight: 700;
            font-family: 'Inter', sans-serif;
        }}
        div[data-testid="stTabs"] button[aria-selected="true"] {{
            color: {COLORS['primary']} !important;
        }}
        div[data-testid="stTabs"] div[data-baseweb="tab-highlight"] {{
            background: {GRADIENT_BTN} !important;
            height: 3px !important;
        }}

        div[data-testid="stExpander"] {{
            background: {COLORS['paper']};
            border: 1px solid {COLORS['border']};
            border-left: 4px solid {COLORS['primary']};
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(30,34,51,0.05);
        }}

        div[data-testid="stDataFrame"] {{
            border: 1px solid {COLORS['border']};
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(30,34,51,0.05);
        }}

        div[data-baseweb="notification"] {{
            border-radius: 12px !important;
            border-left-width: 4px !important;
        }}

        /* ---------------- Beacon brand header ---------------- */
        .beacon-header {{
            display: flex; align-items: center; gap: 12px;
            padding: 4px 0 18px 0;
        }}
        .beacon-mark {{
            position: relative; width: 34px; height: 34px; flex-shrink: 0;
        }}
        .beacon-mark .ring {{
            position: absolute; inset: 0; border-radius: 50%;
            border: 2px solid {COLORS['beacon']}; opacity: 0;
            animation: beacon-pulse 2.4s ease-out infinite;
        }}
        .beacon-mark .dot {{
            position: absolute; top: 11px; left: 11px; width: 12px; height: 12px;
            border-radius: 50%; background: {COLORS['beacon']};
            box-shadow: 0 0 10px 2px rgba(245,158,11,0.55);
        }}
        @keyframes beacon-pulse {{
            0% {{ transform: scale(0.4); opacity: 0.9; }}
            100% {{ transform: scale(1.6); opacity: 0; }}
        }}
        .beacon-wordmark {{
            font-family: 'Space Grotesk', sans-serif; font-weight: 800;
            font-size: 22px; color: {COLORS['ink']}; line-height: 1;
        }}
        .beacon-tagline {{
            font-size: 12px; color: {COLORS['ink_muted']}; margin-top: 2px;
        }}

        /* ---------------- Hero banner ---------------- */
        .hero {{
            background: {GRADIENT_HERO};
            border-radius: 20px;
            padding: 28px 32px;
            margin-bottom: 22px;
            box-shadow: 0 12px 32px rgba(79,70,229,0.28);
            position: relative;
            overflow: hidden;
        }}
        .hero::before {{
            content: ""; position: absolute; top: -60px; right: -60px;
            width: 220px; height: 220px; border-radius: 50%;
            background: rgba(255,255,255,0.08);
        }}
        .hero::after {{
            content: ""; position: absolute; bottom: -80px; right: 90px;
            width: 160px; height: 160px; border-radius: 50%;
            background: rgba(245,158,11,0.14);
        }}
        .hero-icon {{
            display: inline-flex; align-items: center; justify-content: center;
            width: 44px; height: 44px; border-radius: 12px;
            background: rgba(255,255,255,0.16); font-size: 22px;
            margin-bottom: 10px; position: relative; z-index: 1;
        }}
        .hero-title {{
            font-family: 'Space Grotesk', sans-serif; font-weight: 800;
            font-size: 30px; color: #FFFFFF; line-height: 1.15; position: relative; z-index: 1;
        }}
        .hero-subtitle {{
            font-size: 14.5px; color: rgba(255,255,255,0.86); margin-top: 6px;
            max-width: 780px; position: relative; z-index: 1;
        }}

        /* ---------------- Cards ---------------- */
        .card {{
            background: {COLORS['paper']};
            border: 1px solid {COLORS['border']};
            border-left: 4px solid {COLORS['primary']};
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 4px 16px rgba(30,34,51,0.06);
            margin-bottom: 14px;
        }}

        .kpi-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin-bottom: 6px; }}
        .kpi-card {{
            border-radius: 14px; padding: 16px 18px;
            box-shadow: 0 4px 16px rgba(30,34,51,0.08);
            border: 1px solid rgba(0,0,0,0.04);
            position: relative; overflow: hidden;
        }}
        .kpi-card .kpi-icon {{
            font-size: 18px; margin-bottom: 6px; display: inline-block;
        }}
        .kpi-label {{ font-size: 11.5px; font-weight: 700;
                       text-transform: uppercase; letter-spacing: 0.05em; opacity: 0.75; }}
        .kpi-value {{ font-family: 'JetBrains Mono', monospace; font-size: 28px;
                       font-weight: 700; margin-top: 2px; }}
        .kpi-sub {{ font-size: 12px; margin-top: 3px; opacity: 0.7; }}

        .badge {{
            display: inline-flex; align-items: center; gap: 5px;
            padding: 4px 12px; border-radius: 999px;
            font-size: 12px; font-weight: 700; white-space: nowrap;
            box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        }}

        .chip {{
            display: inline-flex; padding: 4px 12px; margin: 2px 4px 2px 0;
            border-radius: 8px; background: {COLORS['primary_soft']};
            color: {COLORS['primary_dark']}; font-size: 12px; font-weight: 700;
        }}

        .avatar {{
            display: inline-flex; align-items: center; justify-content: center;
            width: 36px; height: 36px; border-radius: 50%;
            background: {GRADIENT_BTN}; color: white; font-weight: 700;
            font-family: 'Space Grotesk', sans-serif; font-size: 14px; flex-shrink: 0;
            box-shadow: 0 3px 10px rgba(79,70,229,0.35);
        }}

        .timeline-item {{ border-left: 3px solid {COLORS['primary_soft']}; padding: 0 0 14px 16px; margin-left: 6px; position: relative; }}
        .timeline-item::before {{
            content: ""; position: absolute; left: -8px; top: 2px;
            width: 14px; height: 14px; border-radius: 50%;
            background: {GRADIENT_BTN}; border: 2px solid {COLORS['paper']};
            box-shadow: 0 2px 6px rgba(79,70,229,0.4);
        }}
        .timeline-time {{ font-family: 'JetBrains Mono', monospace; font-size: 11px; color: {COLORS['ink_muted']}; }}
        .timeline-action {{ font-weight: 700; color: {COLORS['ink']}; }}

        .empty-state {{
            text-align: center; padding: 48px 20px; color: {COLORS['ink_muted']};
            background: linear-gradient(160deg, #FFFFFF 0%, {COLORS['primary_soft']} 160%);
            border: 1.5px dashed {COLORS['primary_light']}; border-radius: 16px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def brand_header(tagline: str = "AI Lead Qualification & Outreach"):
    st.markdown(
        _clean_html(f"""
        <div class="beacon-header">
            <div class="beacon-mark">
                <div class="ring"></div>
                <div class="dot"></div>
            </div>
            <div>
                <div class="beacon-wordmark">Beacon</div>
                <div class="beacon-tagline">{_html.escape(tagline)}</div>
            </div>
        </div>
        """),
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str = "", icon: str = "🎯"):
    """Bold gradient page-header banner, used in place of st.title() on every page."""
    subtitle_html = f'<div class="hero-subtitle">{_html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        _clean_html(f"""
        <div class="hero">
            <div class="hero-icon">{icon}</div>
            <div class="hero-title">{_html.escape(title)}</div>
            {subtitle_html}
        </div>
        """),
        unsafe_allow_html=True,
    )


def badge(text: str, kind: str) -> str:
    color = COLORS.get(kind, COLORS["primary"])
    soft = COLORS.get(f"{kind}_soft", COLORS["primary_soft"])
    return f'<span class="badge" style="color:{color};background:{soft};">{_html.escape(text)}</span>'


def classification_badge(classification: str) -> str:
    kind, icon = CLASS_STYLE.get(classification, ("primary", "•"))
    return badge(f"{icon} {classification}", kind)


def status_badge(status: str) -> str:
    kind, icon = STATUS_STYLE.get(status, ("primary", "•"))
    return badge(f"{icon} {status}", kind)


def avatar_initials(name: str, size: int = 36) -> str:
    parts = [p for p in (name or "?").split(" ") if p]
    initials = "".join(p[0].upper() for p in parts[:2]) or "?"
    font_size = max(12, int(size * 0.4))
    return (f'<div class="avatar" style="width:{size}px;height:{size}px;'
            f'font-size:{font_size}px;">{initials}</div>')


def kpi_card(label: str, value, sub: str = "", icon: str = "📊", color_key: str = "primary") -> str:
    color = COLORS.get(color_key, COLORS["primary"])
    soft = COLORS.get(f"{color_key}_soft", COLORS["primary_soft"])
    return _clean_html(f"""
    <div class="kpi-card" style="background:linear-gradient(160deg, {soft} 0%, #FFFFFF 75%); border-top:3px solid {color};">
        <span class="kpi-icon">{icon}</span>
        <div class="kpi-label" style="color:{color};">{_html.escape(label)}</div>
        <div class="kpi-value" style="color:{COLORS['ink']};">{value}</div>
        <div class="kpi-sub" style="color:{COLORS['ink_muted']};">{_html.escape(str(sub))}</div>
    </div>
    """)


def kpi_row(items: list):
    """items: list of (label, value, sub) or (label, value, sub, icon, color_key) tuples,
    rendered as a bold, color-coded responsive grid."""
    cards = []
    for item in items:
        if len(item) == 5:
            label, value, sub, icon, color_key = item
        elif len(item) == 4:
            label, value, sub, icon = item
            color_key = "primary"
        else:
            label, value, sub = item
            icon, color_key = "📊", "primary"
        cards.append(kpi_card(label, value, sub, icon, color_key))
    st.markdown(f'<div class="kpi-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def chip(text: str) -> str:
    return f'<span class="chip">{_html.escape(str(text))}</span>'


def page_sidebar(user, logout_fn=None):
    """Renders the shared branded sidebar nav. Pass logout_fn to show a
    log-out button (app.py does; sub-pages just link back to Home)."""
    with st.sidebar:
        brand_header("Control Tower")
        if user:
            st.markdown(
                f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">'
                f'{avatar_initials(user["name"])}'
                f'<div><div style="font-weight:700;">{_html.escape(user["name"])}</div>'
                f'<div style="font-size:12px;opacity:0.75;">{_html.escape(user["role"])}</div></div></div>',
                unsafe_allow_html=True,
            )
            if logout_fn and st.button("↩ Log out", use_container_width=True):
                logout_fn()
                st.rerun()
            st.divider()
        st.page_link("app.py", label="🏠 Home")
        st.page_link("pages/1_Lead_Intake.py", label="📥 Lead Intake")
        st.page_link("pages/2_Lead_List.py", label="📋 Lead List")
        st.page_link("pages/3_Lead_Details.py", label="🔍 Lead Details")
        st.page_link("pages/4_Email_Approval.py", label="✉️ Email Approval")
        st.page_link("pages/5_Analytics.py", label="📊 Analytics")
        st.page_link("pages/6_Audit_Logs.py", label="📜 Audit Logs")
        st.page_link("pages/7_Settings.py", label="⚙️ Settings")
        st.divider()
        st.caption("Beacon v1.0 · SOC2-style audit trail\nNo email ever sends without approval.")


def empty_state(message: str, icon: str = "🔍"):
    st.markdown(
        f'<div class="empty-state"><div style="font-size:30px;">{icon}</div>'
        f'<div style="margin-top:8px;">{_html.escape(message)}</div></div>',
        unsafe_allow_html=True,
    )
