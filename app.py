"""
app.py
Main entry point for Beacon - the Lead Qualification & Outreach Agent.

Run with:  streamlit run app.py

Other pages live in pages/ and are auto-discovered by Streamlit's
built-in multipage navigation.
"""

from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

from database import init_db, get_leads, get_all_drafts, get_audit_logs
from auth import login, logout, current_user
from theme import inject_css, brand_header, hero, kpi_row, classification_badge, avatar_initials, empty_state, page_sidebar, section_label

st.set_page_config(page_title="Beacon — Lead Qualification & Outreach", page_icon="🛰️", layout="wide")
init_db()
inject_css()


def render_login():
    left, right = st.columns([1.1, 1], gap="large")

    with left:
        brand_header()
        st.markdown(
            "### Turn inbound noise into outbound signal.\n"
            "Beacon enriches every lead, scores it against your Ideal Customer "
            "Profile, and routes Hot leads straight to a drafted, human-approved "
            "outreach email — no email ever sends without a person's sign-off."
        )
        st.markdown(
            "- 🧬 **Enrich** — firmographics, tech stack, buying signals\n"
            "- 🎯 **Score & classify** — explainable 0–100 scoring against your ICP\n"
            "- ✉️ **Draft & approve** — AI drafts, a human always decides\n"
            "- 📜 **Audit everything** — every decision is logged and traceable"
        )

    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 🔐 Sign in")
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="sdr@demo.com")
            password = st.text_input("Password", type="password", placeholder="••••••••••")
            submitted = st.form_submit_button("Log in →", type="primary", use_container_width=True)
            if submitted:
                if login(email, password):
                    st.rerun()
                else:
                    st.error("Invalid email or password.")
        st.markdown("</div>", unsafe_allow_html=True)

        with st.expander("🔑 Demo accounts"):
            st.markdown(
                """
                | Role | Email | Password |
                |---|---|---|
                | SDR | `sdr@demo.com` | `password123` |
                | Sales Manager | `manager@demo.com` | `password123` |
                | Admin | `admin@demo.com` | `password123` |
                """
            )


def render_dashboard():
    user = current_user()
    page_sidebar(user, logout_fn=logout)

    hour = datetime.now().hour
    greeting = "Good morning" if hour < 12 else ("Good afternoon" if hour < 18 else "Good evening")
    hero("Pipeline Overview", f"{greeting}, {user['name'].split(' ')[0]} — here's where every lead stands right now.", "dashboard")

    leads = get_leads()
    drafts = get_all_drafts()
    hot = [l for l in leads if l["classification"] == "Hot"]
    nurture = [l for l in leads if l["classification"] == "Nurture"]
    disq = [l for l in leads if l["classification"] == "Disqualified"]
    unscored = [l for l in leads if l["classification"] == "Unscored"]
    pending_drafts = [d for d in drafts if d["status"] == "Pending Review"]

    avg_score = round(sum(l["score"] for l in leads) / len(leads), 1) if leads else 0
    new_today = [l for l in leads if l.get("created_at", "").startswith(datetime.utcnow().strftime("%Y-%m-%d"))]

    kpi_row([
        ("Total Leads", len(leads), f"+{len(new_today)} today", "inbox", "primary"),
        ("Hot", len(hot), "Needs outreach", "flame", "hot"),
        ("Nurture", len(nurture), "In sequence", "leaf", "nurture"),
        ("Disqualified", len(disq), "Archived", "x-circle", "disqualified"),
        ("Avg Score", avg_score, f"{len(unscored)} unscored", "target", "beacon"),
    ])

    st.write("")
    col_main, col_side = st.columns([2, 1], gap="large")

    with col_main:
        section_label("Needs your attention", "hot", "flame")
        if pending_drafts:
            for d in pending_drafts[:5]:
                lead = next((l for l in leads if l["id"] == d["lead_id"]), None)
                if not lead:
                    continue
                c1, c2, c3 = st.columns([3, 2, 1])
                c1.markdown(f"**{d['subject']}**  \n<span style='color:#6B7280;font-size:13px;'>{lead['company']} · {lead['name']}</span>", unsafe_allow_html=True)
                c2.markdown(classification_badge(lead["classification"]), unsafe_allow_html=True)
                if c3.button("Review →", key=f"home_review_{d['id']}"):
                    st.switch_page("pages/4_Email_Approval.py")
                st.markdown("<hr style='margin:6px 0;border-color:#E4E4F0;'>", unsafe_allow_html=True)
        else:
            empty_state("No drafts waiting on review. You're all caught up.", "check-circle")

        st.write("")
        section_label("Recently added leads", "primary", "inbox")
        if leads:
            df = pd.DataFrame(leads).head(8)
            df["classification"] = df["classification"]
            st.dataframe(
                df[["name", "company", "role", "score", "classification", "status"]],
                use_container_width=True, hide_index=True,
                column_config={
                    "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d"),
                    "classification": st.column_config.TextColumn("Stage"),
                },
            )
        else:
            empty_state("No leads yet — add your first lead to get started.", "inbox")
            if st.button("Go to Lead Intake", type="primary"):
                st.switch_page("pages/1_Lead_Intake.py")

    with col_side:
        section_label("Quick actions", "beacon", "sparkle")
        st.page_link("pages/1_Lead_Intake.py", label="📥 Add new leads", use_container_width=True)
        st.page_link("pages/2_Lead_List.py", label="⚙️ Enrich & score leads", use_container_width=True)
        st.page_link("pages/4_Email_Approval.py", label="✉️ Review outreach drafts", use_container_width=True)
        st.page_link("pages/5_Analytics.py", label="📊 View performance", use_container_width=True)

        st.write("")
        section_label("Funnel snapshot", "unscored", "target")
        total = max(len(leads), 1)
        for label, count, color in [
            ("Hot", len(hot), "#DC2626"), ("Nurture", len(nurture), "#D97706"),
            ("Disqualified", len(disq), "#6B7280"), ("Unscored", len(unscored), "#2563EB"),
        ]:
            pct = round(100 * count / total)
            st.markdown(
                f"<div style='display:flex;justify-content:space-between;font-size:13px;margin-bottom:2px;'>"
                f"<span>{label}</span><span style='font-family:JetBrains Mono, monospace;'>{count}</span></div>"
                f"<div style='background:#E4E4F0;border-radius:6px;height:8px;margin-bottom:10px;'>"
                f"<div style='background:{color};width:{pct}%;height:8px;border-radius:6px;'></div></div>",
                unsafe_allow_html=True,
            )

        recent_logs = get_audit_logs()[:5]
        if recent_logs:
            st.write("")
            section_label("Latest activity", "success", "document")
            for entry in recent_logs:
                st.markdown(
                    f"<div class='timeline-item'><div class='timeline-time'>"
                    f"{entry['timestamp'][:16].replace('T',' ')}</div>"
                    f"<div class='timeline-action'>{entry['action']}</div>"
                    f"<div style='font-size:12px;color:#6B7280;'>by {entry['actor']}</div></div>",
                    unsafe_allow_html=True,
                )


if current_user():
    render_dashboard()
else:
    render_login()
