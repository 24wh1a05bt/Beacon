"""Settings: Module 3 (ICP - editable by Sales Manager/Admin), Admin API key
configuration, user list, and Module 11 fairness & governance rules (read-only)."""

import pandas as pd
import streamlit as st

from auth import require_login, current_user, logout
from database import get_icp, update_icp, get_all_users, get_leads
from utils import PROTECTED_FIELDS
from theme import inject_css, page_sidebar, hero, chip, section_label
from ai_client import get_api_key

st.set_page_config(page_title="Settings · Beacon", page_icon="⚙️", layout="wide")
user = require_login()
inject_css()
page_sidebar(user, logout_fn=logout)

hero("Settings", "Configure the ICP, connect an AI provider, manage users, and review fairness rules.", "gear")

tab_icp, tab_ai, tab_users, tab_fairness = st.tabs(
    ["🎯  ICP Settings", "🤖  AI Configuration", "👥  Users", "⚖️  Fairness & Governance"]
)

with tab_icp:
    if user["role"] not in ("Sales Manager", "Admin"):
        st.info("Only Sales Managers and Admins can modify the Ideal Customer Profile. "
                "You can view the current settings below.")

    icp = get_icp()
    editable = user["role"] in ("Sales Manager", "Admin")

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("**Target profile**")
    industries = st.text_input("Target industries (comma-separated)",
                                value=", ".join(icp["industry_targets"]), disabled=not editable)
    c1, c2 = st.columns(2)
    rev_min = c1.number_input("Revenue min ($)", value=int(icp["revenue_min"]), step=100_000, disabled=not editable)
    rev_max = c2.number_input("Revenue max ($)", value=int(icp["revenue_max"]), step=100_000, disabled=not editable)
    emp_min = c1.number_input("Employee count min", value=int(icp["employee_min"]), step=10, disabled=not editable)
    emp_max = c2.number_input("Employee count max", value=int(icp["employee_max"]), step=10, disabled=not editable)
    job_titles = st.text_input("Target job titles (comma-separated)",
                                value=", ".join(icp["job_titles"]), disabled=not editable)
    intent_keywords = st.text_input("Buying intent keywords (comma-separated)",
                                     value=", ".join(icp["buying_intent_keywords"]), disabled=not editable)
    growth = st.text_input("Company growth stage", value=icp["company_growth"], disabled=not editable)
    st.markdown("".join(chip(t) for t in icp["industry_targets"]), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("**Scoring weights** (should total 100)")
    w = icp["weights"]
    wc = st.columns(6)
    weights = {}
    labels = [("industry_match", "Industry"), ("decision_maker", "Decision Maker"),
              ("buying_intent", "Buying Intent"), ("revenue", "Revenue"),
              ("company_size", "Company Size"), ("technology_match", "Technology")]
    for i, (key, lbl) in enumerate(labels):
        weights[key] = wc[i].number_input(lbl, value=int(w.get(key, 0)), min_value=0, max_value=100,
                                           disabled=not editable, key=f"w_{key}")
    total_weight = sum(weights.values())
    st.progress(min(total_weight, 100) / 100, text=f"Total: {total_weight} / 100")
    st.markdown("</div>", unsafe_allow_html=True)

    if editable and st.button("💾 Save ICP settings", type="primary"):
        if total_weight != 100:
            st.warning(f"Weights currently total {total_weight}, not 100. Saved anyway — "
                       "scores will still be clamped to the 0-100 range.")
        update_icp({
            "industry_targets": [x.strip() for x in industries.split(",") if x.strip()],
            "revenue_min": rev_min, "revenue_max": rev_max,
            "employee_min": emp_min, "employee_max": emp_max,
            "job_titles": [x.strip() for x in job_titles.split(",") if x.strip()],
            "buying_intent_keywords": [x.strip() for x in intent_keywords.split(",") if x.strip()],
            "company_growth": growth,
            "weights": weights,
        })
        st.success("✅ ICP settings saved.")
        st.rerun()

with tab_ai:
    if user["role"] != "Admin":
        st.info("Only Admins can configure API keys.")
    else:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        connected = bool(get_api_key())
        st.markdown(("🟢 **Connected** — AI enrichment and email drafting are live." if connected
                     else "⚪ **Not connected** — running in deterministic demo/mock mode."))
        current_key = st.session_state.get("openai_api_key", "")
        new_key = st.text_input("OpenAI API key", value=current_key, type="password",
                                 help="Stored only in this browser session. For production, set the "
                                      "OPENAI_API_KEY environment variable or Streamlit secrets instead.")
        if st.button("Save key for this session", type="primary"):
            st.session_state["openai_api_key"] = new_key
            st.success("Key saved for this session.")
            st.rerun()
        st.caption("Preferred for deployment: add `OPENAI_API_KEY` to `.streamlit/secrets.toml` "
                   "or as an environment variable — see `.env.example`.")
        st.markdown("</div>", unsafe_allow_html=True)

with tab_users:
    if user["role"] != "Admin":
        st.info("Only Admins can manage users.")
    else:
        users = get_all_users()
        st.dataframe(pd.DataFrame(users), use_container_width=True, hide_index=True)
        st.caption("Full user management (add/remove/reset password) belongs in the FastAPI backend "
                   "with POST /register per the spec's API endpoints (Module 9).")

with tab_fairness:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    section_label("Module 11 — Fairness & Governance", "hot", "shield")
    st.error("🚫 The AI must **never** use the following as scoring or enrichment inputs:")
    st.markdown("".join(chip(f.capitalize()) for f in sorted(PROTECTED_FIELDS)), unsafe_allow_html=True)
    st.write("")
    st.success("✅ Allowed inputs:")
    st.markdown("".join(chip(t) for t in ["Industry", "Revenue", "Company Size", "Technology",
                                           "Buying Intent", "Job Role", "Company Growth"]), unsafe_allow_html=True)
    st.write("")
    st.info("This is enforced in code by `utils.assert_no_protected_fields()`, which every scoring "
            "call passes through before computing a score. Every classification includes a "
            "human-readable business reason (see Lead Details → Scoring tab).")
    st.markdown("</div>", unsafe_allow_html=True)
