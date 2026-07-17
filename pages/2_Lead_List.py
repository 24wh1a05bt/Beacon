"""Lead List: view/filter leads, run enrichment + scoring + classification + routing."""

import pandas as pd
import streamlit as st

from auth import require_login, current_user, logout
from database import get_leads, update_lead, upsert_enrichment, get_icp, log_action
from enrichment import enrich_lead
from scoring import score_lead
from theme import inject_css, page_sidebar, hero, kpi_row, empty_state, section_label
from ai_client import get_api_key

st.set_page_config(page_title="Lead List · Beacon", page_icon="📋", layout="wide")
require_login()
user = current_user()
inject_css()
page_sidebar(user, logout_fn=logout)

hero("Lead List", "Filter, enrich, score, and classify every lead against your Ideal Customer Profile.", "list")

use_ai = bool(get_api_key())
if use_ai:
    st.success("🤖 AI-assisted enrichment is **active** (OpenAI key detected).", icon="🤖")
else:
    st.info("🧪 Running in **demo mode** with deterministic mock enrichment — add an OpenAI key in "
            "⚙️ Settings → AI Configuration to switch on live GPT enrichment.", icon="🧪")

all_leads = get_leads()
kpi_row([
    ("Total", len(all_leads), "leads in system", "inbox", "primary"),
    ("Hot", len([l for l in all_leads if l["classification"] == "Hot"]), "", "flame", "hot"),
    ("Nurture", len([l for l in all_leads if l["classification"] == "Nurture"]), "", "leaf", "nurture"),
    ("Disqualified", len([l for l in all_leads if l["classification"] == "Disqualified"]), "", "x-circle", "disqualified"),
    ("Unscored", len([l for l in all_leads if l["classification"] == "Unscored"]), "need processing", "help-circle", "unscored"),
])
st.write("")

f1, f2, f3 = st.columns([1, 1, 2])
status_filter = f1.selectbox("Status", ["All", "New", "Enriched", "Scored", "Archived"])
class_filter = f2.selectbox("Classification", ["All", "Unscored", "Hot", "Nurture", "Disqualified"])
search = f3.text_input("🔎 Search company / name", placeholder="e.g. Acme, Jane Doe...")

leads = get_leads(
    status=None if status_filter == "All" else status_filter,
    classification=None if class_filter == "All" else class_filter,
)
if search:
    s = search.lower()
    leads = [l for l in leads if s in (l["name"] or "").lower() or s in (l["company"] or "").lower()]

bulk_col1, bulk_col2 = st.columns([1, 3])
with bulk_col1:
    unscored_count = len([l for l in leads if l["classification"] == "Unscored"])
    run_bulk = st.button(f"⚙️ Enrich + Score all unscored ({unscored_count})", type="primary",
                          disabled=unscored_count == 0)
with bulk_col2:
    st.caption(f"Showing **{len(leads)}** of {len(all_leads)} total leads")

if run_bulk:
    icp = get_icp()
    targets = [l for l in leads if l["classification"] == "Unscored"]
    progress = st.progress(0.0, text="Processing leads...")
    for i, lead in enumerate(targets):
        enrichment = enrich_lead(lead, use_ai=use_ai)
        upsert_enrichment(lead["id"], enrichment)
        log_action(lead["id"], "Lead Enriched", prompt=str(lead), response=str(enrichment), actor=user["name"])

        result = score_lead(lead, enrichment, icp)
        update_lead(lead["id"], {
            "score": result["score"],
            "classification": result["classification"],
            "classification_reason": " | ".join(result["reasons"]),
            "status": "Scored",
        })
        log_action(
            lead["id"], "Lead Scored",
            reason=result["reasons"][-1],
            response=f"score={result['score']} class={result['classification']}",
            actor=user["name"],
        )
        progress.progress((i + 1) / max(len(targets), 1), text=f"Processed {lead['company']}")
    st.success(f"✅ Enriched and scored {len(targets)} lead(s).")
    st.rerun()

st.write("")
if leads:
    df = pd.DataFrame(leads)
    st.dataframe(
        df[["id", "name", "company", "role", "email", "score", "classification", "status", "source"]],
        use_container_width=True, hide_index=True,
        column_config={
            "id": st.column_config.NumberColumn("ID", width="small"),
            "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d"),
            "classification": st.column_config.TextColumn("Stage"),
            "source": st.column_config.TextColumn("Source", width="small"),
        },
    )

    st.divider()
    section_label("Open a lead", "primary", "search")
    options = {f"#{l['id']} — {l['name']} ({l['company']})": l["id"] for l in leads}
    c1, c2 = st.columns([3, 1])
    choice = c1.selectbox("Select a lead to view details", list(options.keys()), label_visibility="collapsed")
    if c2.button("View details →", type="primary", use_container_width=True):
        st.session_state["selected_lead_id"] = options[choice]
        st.switch_page("pages/3_Lead_Details.py")
else:
    empty_state("No leads match these filters. Try clearing the search or adding new leads.", "search")
