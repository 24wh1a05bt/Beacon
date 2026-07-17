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


# Feather/Linear-style stroke icon set — replaces emoji in hero banners and
# KPI cards so the app reads as a designed product rather than a demo.
_ICONS = {
    "dashboard": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "inbox": '<path d="M3 12h4.5l1.5 3h6l1.5-3H21"/><path d="M5 12 3 6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2l-2 6"/><path d="M3 12v6a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-6"/>',
    "list": '<line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><circle cx="3.5" cy="6" r="1" fill="currentColor" stroke="none"/><circle cx="3.5" cy="12" r="1" fill="currentColor" stroke="none"/><circle cx="3.5" cy="18" r="1" fill="currentColor" stroke="none"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><line x1="20" y1="20" x2="15.5" y2="15.5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><polyline points="3,7 12,13 21,7"/>',
    "chart": '<rect x="4" y="12" width="3.6" height="8" rx="1" fill="currentColor" stroke="none"/><rect x="10.2" y="6" width="3.6" height="14" rx="1" fill="currentColor" stroke="none"/><rect x="16.4" y="14" width="3.6" height="6" rx="1" fill="currentColor" stroke="none"/>',
    "document": '<rect x="5" y="3" width="14" height="18" rx="2"/><line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="13" y2="16"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8" stroke-dasharray="2.6 2.6"/>',
    "flame": '<path d="M12 3c3 4 6 6 6 10a6 6 0 0 1-12 0c0-2 1-3 2-4-.5 2 .5 3 2 3s2.5-1.5 1-3c-1.5-1.5-2-4 1-6z" fill="currentColor" stroke="none"/>',
    "leaf": '<path d="M20 4C10 4 4 10 4 18c8 0 14-6 14-14z" fill="currentColor" stroke="none"/><line x1="6.5" y1="17.5" x2="16" y2="8" stroke="white" stroke-width="1.3"/>',
    "x-circle": '<circle cx="12" cy="12" r="9"/><line x1="9" y1="9" x2="15" y2="15"/><line x1="15" y1="9" x2="9" y2="15"/>',
    "check-circle": '<circle cx="12" cy="12" r="9"/><polyline points="8,12.5 11,15.5 16,9"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4.3"/><circle cx="12" cy="12" r="1.1" fill="currentColor" stroke="none"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><line x1="12" y1="12" x2="12" y2="7"/><line x1="12" y1="12" x2="16" y2="14"/>',
    "users": '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 20c0-3.5 2.5-6 5.5-6s5.5 2.5 5.5 6"/><circle cx="17" cy="9" r="2.6"/><path d="M15.2 14.3c2.2.7 3.8 2.9 3.8 5.7"/>',
    "shield": '<path d="M12 3l7 3v6c0 5-3.5 8-7 9-3.5-1-7-4-7-9V6z"/><polyline points="9,12 11,14.5 15,9.5"/>',
    "sparkle": '<path d="M12 3l1.4 5.6L19 10l-5.6 1.4L12 17l-1.4-5.6L5 10l5.6-1.4z" fill="currentColor" stroke="none"/>',
    "plug": '<path d="M8 3v4M16 3v4M6 8h12v3a6 6 0 0 1-12 0V8z"/><path d="M9 17v2a1 1 0 0 0 1 1h4a1 1 0 0 0 1-1v-2"/>',
    "send": '<path d="M3 11.5 20 4 12.5 20 10 13 3 11.5z" fill="currentColor" stroke="none"/>',
    "layers": '<path d="M12 3 21 8 12 13 3 8z"/><path d="M3 12l9 5 9-5"/><path d="M3 16l9 5 9-5"/>',
    "help-circle": '<circle cx="12" cy="12" r="9"/><path d="M9.3 9.2a2.7 2.7 0 1 1 3.9 2.4c-.9.5-1.3 1-1.3 1.9"/><circle cx="12" cy="16.7" r=".7" fill="currentColor" stroke="none"/>',
}


def svg_icon(key: str, size: int = 20, color: str = "currentColor", stroke_width: float = 1.8) -> str:
    inner = _ICONS.get(key, _ICONS["dashboard"])
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{stroke_width}" stroke-linecap="round" '
            f'stroke-linejoin="round" style="display:block;">{inner}</svg>')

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

        div[data-testid="stTabs"] div[data-baseweb="tab-list"] {{
            gap: 4px; background: {COLORS['paper']}; padding: 4px;
            border-radius: 12px; border: 1px solid {COLORS['border']};
            box-shadow: 0 2px 8px rgba(30,34,51,0.04);
        }}
        div[data-testid="stTabs"] button[role="tab"] {{
            font-weight: 700;
            font-family: 'Inter', sans-serif;
            border-radius: 8px !important;
            color: {COLORS['ink_muted']};
            transition: all 0.15s ease;
        }}
        div[data-testid="stTabs"] button[role="tab"]:hover {{
            background: {COLORS['primary_soft']};
            color: {COLORS['primary_dark']};
        }}
        div[data-testid="stTabs"] button[aria-selected="true"] {{
            color: #FFFFFF !important;
            background: {GRADIENT_BTN} !important;
        }}
        div[data-testid="stTabs"] div[data-baseweb="tab-highlight"] {{
            display: none !important;
        }}
        div[data-testid="stTabs"] div[data-baseweb="tab-border"] {{
            display: none !important;
        }}

        div[data-testid="stExpander"] {{
            background: {COLORS['paper']};
            border: 1px solid {COLORS['border']};
            border-left: 4px solid {COLORS['primary']};
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(30,34,51,0.05);
            transition: box-shadow 0.18s ease;
        }}
        div[data-testid="stExpander"]:hover {{
            box-shadow: 0 6px 18px rgba(30,34,51,0.09);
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

        /* ---------------- Form inputs ---------------- */
        .stTextInput label, .stTextArea label, .stNumberInput label,
        .stSelectbox label, .stMultiSelect label, .stDateInput label {{
            font-size: 12.5px !important; font-weight: 700 !important;
            letter-spacing: 0.02em; color: {COLORS['ink']} !important;
            text-transform: uppercase; opacity: 0.72;
        }}
        div[data-baseweb="base-input"], div[data-baseweb="textarea"],
        div[data-baseweb="select"] > div {{
            border-radius: 10px !important;
            border-color: {COLORS['border']} !important;
            transition: border-color 0.15s ease, box-shadow 0.15s ease;
        }}
        div[data-baseweb="base-input"]:focus-within, div[data-baseweb="textarea"]:focus-within,
        div[data-baseweb="select"] > div:focus-within {{
            border-color: {COLORS['primary']} !important;
            box-shadow: 0 0 0 3px {COLORS['primary_soft']} !important;
        }}
        .stTextInput input, .stTextArea textarea, .stNumberInput input {{
            border-radius: 10px !important;
        }}
        div[data-testid="stFileUploaderDropzone"] {{
            border-radius: 12px !important; border: 1.5px dashed {COLORS['primary_light']} !important;
            background: {COLORS['primary_soft']} !important;
        }}
        div[data-testid="stForm"] {{
            border: 1px solid {COLORS['border']}; border-radius: 14px;
            padding: 4px 4px 0 4px; background: transparent;
        }}

        /* ---------------- Progress / gauges ---------------- */
        div[data-testid="stProgress"] > div > div {{
            background: {GRADIENT_BTN} !important;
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
        .hero-texture {{
            position: absolute; inset: 0;
            background-image: repeating-linear-gradient(115deg, rgba(255,255,255,0.05) 0px, rgba(255,255,255,0.05) 1px, transparent 1px, transparent 14px);
            pointer-events: none;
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
            transition: box-shadow 0.18s ease;
        }}
        .card:hover {{ box-shadow: 0 8px 22px rgba(30,34,51,0.10); }}

        .kpi-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin-bottom: 6px; }}
        .kpi-card {{
            border-radius: 14px; padding: 16px 18px;
            box-shadow: 0 4px 16px rgba(30,34,51,0.08);
            border: 1px solid rgba(0,0,0,0.04);
            position: relative; overflow: hidden;
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 10px 24px rgba(30,34,51,0.14);
        }}
        .kpi-card .kpi-icon {{
            display: inline-flex; align-items: center; justify-content: center;
            width: 30px; height: 30px; border-radius: 8px;
            background: rgba(255,255,255,0.65); margin-bottom: 8px;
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


def hero(title: str, subtitle: str = "", icon: str = "dashboard"):
    """Bold gradient page-header banner, used in place of st.title() on every page."""
    subtitle_html = f'<div class="hero-subtitle">{_html.escape(subtitle)}</div>' if subtitle else ""
    icon_svg = svg_icon(icon, size=22, color="#FFFFFF", stroke_width=1.8)
    st.markdown(
        _clean_html(f"""
        <div class="hero">
            <div class="hero-texture"></div>
            <div class="hero-icon">{icon_svg}</div>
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


def kpi_card(label: str, value, sub: str = "", icon: str = "dashboard", color_key: str = "primary") -> str:
    color = COLORS.get(color_key, COLORS["primary"])
    soft = COLORS.get(f"{color_key}_soft", COLORS["primary_soft"])
    icon_svg = svg_icon(icon, size=18, color=color, stroke_width=1.9)
    return _clean_html(f"""
    <div class="kpi-card" style="background:linear-gradient(160deg, {soft} 0%, #FFFFFF 75%); border-top:3px solid {color};">
        <span class="kpi-icon">{icon_svg}</span>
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
            icon, color_key = "dashboard", "primary"
        cards.append(kpi_card(label, value, sub, icon, color_key))
    st.markdown(f'<div class="kpi-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def chip(text: str) -> str:
    return f'<span class="chip">{_html.escape(str(text))}</span>'


def section_label(text: str, color_key: str = "primary", icon: str = None):
    """A small, styled section heading (colored dot or icon + uppercase label +
    thin rule) — used instead of raw '##### Text' markdown for a designed feel."""
    color = COLORS.get(color_key, COLORS["primary"])
    icon_html = f'<span style="display:inline-flex;">{svg_icon(icon, size=15, color=color, stroke_width=2)}</span>' if icon else \
        f'<span style="width:7px;height:7px;border-radius:50%;background:{color};display:inline-block;"></span>'
    st.markdown(
        _clean_html(f"""
        <div style="display:flex;align-items:center;gap:8px;margin:6px 0 10px 0;">
            {icon_html}
            <span style="font-size:12.5px;font-weight:800;letter-spacing:0.06em;text-transform:uppercase;color:{color};">{_html.escape(text)}</span>
            <span style="flex:1;height:1px;background:{COLORS['border']};"></span>
        </div>
        """),
        unsafe_allow_html=True,
    )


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


def empty_state(message: str, icon: str = "search"):
    icon_svg = svg_icon(icon, size=26, color=COLORS["primary"], stroke_width=1.7)
    st.markdown(
        _clean_html(f"""
        <div class="empty-state">
            <div style="display:inline-flex;align-items:center;justify-content:center;width:56px;height:56px;border-radius:50%;background:{COLORS['primary_soft']};margin:0 auto;">{icon_svg}</div>
            <div style="margin-top:12px;">{_html.escape(message)}</div>
        </div>
        """),
        unsafe_allow_html=True,
    )
