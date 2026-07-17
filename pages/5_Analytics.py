"""Module 13 - Evaluation Metrics dashboard."""

from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from auth import require_login, current_user, logout
from database import get_leads, get_all_drafts, get_audit_logs
from theme import inject_css, page_sidebar, hero, kpi_row, empty_state, COLORS, section_label

st.set_page_config(page_title="Analytics · Beacon", page_icon="📊", layout="wide")
require_login()
user = current_user()
inject_css()
page_sidebar(user, logout_fn=logout)

hero("Analytics", "Module 13 evaluation metrics: score accuracy proxy, approval rate, conversion funnel, and fairness compliance.", "chart")

leads = get_leads()
drafts = get_all_drafts()

if not leads:
    empty_state("No lead data yet — analytics will populate once leads are scored.", "chart")
    st.stop()

df = pd.DataFrame(leads)
scored = df[df["classification"] != "Unscored"]
avg_score = round(scored["score"].mean(), 1) if len(scored) else 0

approved = [d for d in drafts if d["status"] in ("Approved", "Sent")]
total_reviewed = [d for d in drafts if d["status"] != "Pending Review"]
approval_rate = round(100 * len(approved) / len(total_reviewed), 1) if total_reviewed else 0

# Average time from lead creation to first email draft — a response-speed proxy (Module 13)
draft_lead_pairs = []
lead_by_id = {l["id"]: l for l in leads}
for d in drafts:
    lead = lead_by_id.get(d["lead_id"])
    if lead and lead.get("created_at") and d.get("created_at"):
        try:
            delta = (datetime.fromisoformat(d["created_at"]) - datetime.fromisoformat(lead["created_at"])).total_seconds()
            draft_lead_pairs.append(delta)
        except Exception:
            pass
avg_response_hours = round(sum(draft_lead_pairs) / len(draft_lead_pairs) / 3600, 2) if draft_lead_pairs else None

kpi_row([
    ("Total Leads", len(df), "", "inbox", "primary"),
    ("Scored Leads", len(scored), f"{len(df) - len(scored)} unscored", "check-circle", "unscored"),
    ("Avg Lead Score", avg_score, "out of 100", "target", "beacon"),
    ("Human Approval Rate", f"{approval_rate}%", f"{len(total_reviewed)} reviewed", "shield", "success"),
    ("Avg Response Time", f"{avg_response_hours}h" if avg_response_hours is not None else "—", "lead → first draft", "clock", "hot"),
])

st.write("")
col1, col2 = st.columns(2)
PLOTLY_TEMPLATE = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color=COLORS["ink"]),
)

with col1:
    section_label("Classification distribution", "primary", "dashboard")
    class_counts = df["classification"].value_counts().reset_index()
    class_counts.columns = ["classification", "count"]
    fig = px.pie(class_counts, names="classification", values="count", hole=0.55,
                 color="classification",
                 color_discrete_map={"Hot": COLORS["hot"], "Nurture": COLORS["nurture"],
                                      "Disqualified": COLORS["disqualified"], "Unscored": COLORS["unscored"]})
    fig.update_layout(**PLOTLY_TEMPLATE, showlegend=True, margin=dict(t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    section_label("Score distribution", "beacon", "chart")
    if len(scored):
        fig2 = px.histogram(scored, x="score", nbins=20, color_discrete_sequence=[COLORS["primary"]])
        fig2.update_layout(**PLOTLY_TEMPLATE, margin=dict(t=10, b=10), bargap=0.05)
        st.plotly_chart(fig2, use_container_width=True)
    else:
        empty_state("No scored leads yet.", "target")

st.divider()
col3, col4 = st.columns(2)

with col3:
    section_label("Email draft outcomes", "unscored", "mail")
    if drafts:
        ddf = pd.DataFrame(drafts)
        status_counts = ddf["status"].value_counts().reset_index()
        status_counts.columns = ["status", "count"]
        fig3 = px.bar(status_counts, x="status", y="count", color="status",
                      color_discrete_map={"Pending Review": COLORS["nurture"], "Approved": COLORS["success"],
                                          "Rejected": COLORS["hot"], "Sent": COLORS["unscored"]})
        fig3.update_layout(**PLOTLY_TEMPLATE, showlegend=False, margin=dict(t=10, b=10))
        st.plotly_chart(fig3, use_container_width=True)
    else:
        empty_state("No email drafts generated yet.", "mail")

with col4:
    section_label("SQL conversion funnel (proxy)", "success", "layers")
    funnel_df = pd.DataFrame({
        "stage": ["Leads Received", "Enriched/Scored", "Hot", "Email Approved", "Email Sent"],
        "count": [
            len(df), len(scored), len(df[df["classification"] == "Hot"]),
            len([d for d in drafts if d["status"] in ("Approved", "Sent")]),
            len([d for d in drafts if d["status"] == "Sent"]),
        ],
    })
    fig4 = px.funnel(funnel_df, x="count", y="stage", color_discrete_sequence=[COLORS["primary"]])
    fig4.update_layout(**PLOTLY_TEMPLATE, margin=dict(t=10, b=10))
    st.plotly_chart(fig4, use_container_width=True)

st.divider()
st.markdown(
    f'<div class="card">✅ <b>Fairness Compliance:</b> all scoring inputs are restricted to industry, '
    f'revenue, company size, technology, buying intent, job role, and company growth. Protected '
    f'attributes are hard-blocked in code — see ⚙️ Settings → Fairness & Governance for details.</div>',
    unsafe_allow_html=True,
)
