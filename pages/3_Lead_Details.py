"""Lead Details: full profile, enrichment data, score breakdown, routing status, audit trail."""

import plotly.graph_objects as go
import streamlit as st

from auth import require_login, current_user, logout
from database import (get_leads, get_lead, get_enrichment, get_icp, update_lead,
                       upsert_enrichment, insert_email_draft, get_latest_draft,
                       get_audit_logs, log_action)
from enrichment import enrich_lead
from scoring import score_lead
from email_agent import generate_email
from theme import (inject_css, page_sidebar, hero, classification_badge, avatar_initials,
                    chip, empty_state, COLORS, CLASS_STYLE)
from ai_client import get_api_key

st.set_page_config(page_title="Lead Details · Beacon", page_icon="🔍", layout="wide")
require_login()
user = current_user()
inject_css()
page_sidebar(user, logout_fn=logout)

hero("Lead Details", "Full profile, enrichment data, explainable scoring, and routing — all in one place.", "search")

leads = get_leads()
if not leads:
    empty_state("No leads yet. Add one from Lead Intake.", "inbox")
    st.stop()

default_id = st.session_state.get("selected_lead_id", leads[0]["id"])
id_options = {f"#{l['id']} — {l['name']} ({l['company']})": l["id"] for l in leads}
default_label = next((k for k, v in id_options.items() if v == default_id), list(id_options.keys())[0])
label = st.selectbox("Lead", list(id_options.keys()), index=list(id_options.keys()).index(default_label))
lead_id = id_options[label]
st.session_state["selected_lead_id"] = lead_id

lead = get_lead(lead_id)
enrichment = get_enrichment(lead_id)
icp = get_icp()

class_kind = CLASS_STYLE.get(lead["classification"], ("primary", "•"))[0]
accent = COLORS.get(class_kind, COLORS["primary"])
accent_soft = COLORS.get(f"{class_kind}_soft", COLORS["primary_soft"])

st.markdown(
    f'<div class="card" style="border-left-color:{accent};background:linear-gradient(135deg, {accent_soft} 0%, #FFFFFF 55%);">',
    unsafe_allow_html=True,
)
col1, col2, col3 = st.columns([0.4, 2, 1])
with col1:
    st.markdown(avatar_initials(lead["name"], size=60), unsafe_allow_html=True)
with col2:
    st.markdown(f"### {lead['name']}")
    st.write(f"**{lead['role'] or '—'}** at **{lead['company']}**")
    st.caption(f"✉️ {lead['email'] or '—'}   ·   📞 {lead['phone'] or '—'}   ·   🌐 {lead['website'] or '—'}   ·   📍 {lead['country'] or '—'}")
    if lead["notes"]:
        st.caption(f"📝 {lead['notes']}")
with col3:
    st.markdown(classification_badge(lead["classification"]), unsafe_allow_html=True)
    st.caption(f"Status: **{lead['status']}**  ·  Source: {lead['source']}")
st.markdown("</div>", unsafe_allow_html=True)

st.write("")
t1, t2, t3, t4 = st.tabs(["🧬  Enrichment", "🎯  Scoring", "📬  Outreach", "📜  History"])

with t1:
    use_ai = bool(get_api_key())
    c1, c2 = st.columns([1, 3])
    if c1.button("Run enrichment" + (" (AI)" if use_ai else " (mock)"), type="primary"):
        data = enrich_lead(lead, use_ai=use_ai)
        upsert_enrichment(lead_id, data)
        log_action(lead_id, "Lead Enriched", response=str(data), actor=user["name"])
        st.rerun()

    if enrichment:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"**Industry**  \n{enrichment['industry']}")
        c1.markdown(f"**Company size**  \n{enrichment['company_size']}")
        c1.markdown(f"**Employees**  \n{enrichment['employee_count']}")
        c2.markdown(f"**Revenue**  \n{enrichment['revenue']}")
        c2.markdown(f"**Funding**  \n{enrichment['funding']}")
        c2.markdown(f"**Decision maker status**  \n{enrichment['decision_maker_status']}")
        c3.markdown(f"**Technology stack**  \n{enrichment['technology_stack']}")
        c3.markdown(f"**Buying signals**  \n{enrichment['buying_signals']}")
        c3.markdown(f"**LinkedIn**  \n{enrichment['linkedin']}")
        st.markdown("</div>", unsafe_allow_html=True)

        tags = [enrichment["industry"], enrichment["company_size"] + " employees",
                enrichment["funding"], enrichment["decision_maker_status"]]
        st.markdown("".join(chip(t) for t in tags if t), unsafe_allow_html=True)
    else:
        empty_state("No enrichment data yet. Click 'Run enrichment' above.", "sparkle")

with t2:
    c1, c2 = st.columns([1, 3])
    if c1.button("Score this lead", disabled=(enrichment is None), type="primary"):
        result = score_lead(lead, enrichment, icp)
        update_lead(lead_id, {
            "score": result["score"],
            "classification": result["classification"],
            "classification_reason": " | ".join(result["reasons"]),
            "status": "Scored",
        })
        log_action(lead_id, "Lead Scored", reason=result["reasons"][-1],
                   response=f"score={result['score']}", actor=user["name"])
        st.rerun()
    if enrichment is None:
        c2.caption("Run enrichment first.")

    if lead["score"] or lead["classification"] != "Unscored":
        gauge_color = {"Hot": COLORS["hot"], "Nurture": COLORS["nurture"],
                       "Disqualified": COLORS["disqualified"]}.get(lead["classification"], COLORS["primary"])
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=lead["score"],
            number={"suffix": " / 100", "font": {"size": 32}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": gauge_color},
                "steps": [
                    {"range": [0, 50], "color": "#F1F1F5"},
                    {"range": [50, 80], "color": "#FEF3E2"},
                    {"range": [80, 100], "color": "#FDECEC"},
                ],
                "threshold": {"line": {"color": gauge_color, "width": 3}, "value": lead["score"]},
            },
        ))
        fig.update_layout(height=220, margin=dict(l=20, r=20, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    if lead["classification_reason"]:
        st.write("**Reasoning behind this score:**")
        for r in lead["classification_reason"].split(" | "):
            st.markdown(f"- {r}")

with t3:
    if lead["classification"] == "Hot":
        st.caption("Routing: Lead → Email Draft → Human Approval → CRM → Email Sent")
        if st.button("✨ Draft outreach email", type="primary"):
            result = {"score": lead["score"], "classification": lead["classification"]}
            draft = generate_email(lead, enrichment or {}, result)
            insert_email_draft(lead_id, draft["subject"], draft["body"])
            log_action(lead_id, "Email Drafted", prompt=str(lead), response=str(draft), actor=user["name"])
            st.rerun()

        draft = get_latest_draft(lead_id)
        if draft:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f"**Subject:** {draft['subject']}")
            st.text(draft["body"])
            st.caption(f"Status: {draft['status']}  |  Version: {draft['version']}")
            st.markdown("</div>", unsafe_allow_html=True)
            st.page_link("pages/4_Email_Approval.py", label="Go review this in Email Approval →")
    elif lead["classification"] == "Nurture":
        st.caption("Routing: Lead → Marketing Sequence → CRM")
        st.info("This lead is enrolled in the nurture marketing sequence (simulated CRM sync).")
    elif lead["classification"] == "Disqualified":
        st.caption("Routing: Lead → Archive → Reason Logged")
        st.warning(f"Disqualified reason: {lead['classification_reason']}")
    else:
        empty_state("Score this lead to determine routing.", "target")

with t4:
    logs = get_audit_logs(lead_id)
    if logs:
        for entry in logs:
            st.markdown(
                f"<div class='timeline-item'><div class='timeline-time'>{entry['timestamp'][:19].replace('T',' ')}</div>"
                f"<div class='timeline-action'>{entry['action']}</div>"
                f"<div style='font-size:13px;color:#6B7280;'>by {entry['actor']}"
                f"{' — ' + entry['reason'] if entry['reason'] else ''}</div></div>",
                unsafe_allow_html=True,
            )
    else:
        empty_state("No audit history for this lead yet.", "document")
