import streamlit as st
import json
from app.services.triage_service import TriageService
from app.services.account_health_service import AccountHealthService
from app.schemas.triage import TriageRequest
from app.repositories.account_repository import AccountRepository

st.set_page_config(
    page_title="Zycus AI — Support & TAM Intelligence Platform",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Zycus AI — Support & TAM Intelligence Platform")
st.markdown("Internal AI tooling for Technical Support Triage and Technical Account Management (TAM).")

tab1, tab2 = st.tabs(["🎫 Task 1 — Ticket Triage Agent", "📊 Task 2 — TAM Account Brief"])

# Initialize services
@st.cache_resource
def get_services():
    triage_svc = TriageService()
    health_svc = AccountHealthService()
    acc_repo = AccountRepository()
    return triage_svc, health_svc, acc_repo

triage_svc, health_svc, acc_repo = get_services()

# --- TAB 1: TICKET TRIAGE ---
with tab1:
    st.header("Intelligent Ticket Triage Pipeline")
    st.markdown("Classifies raw support tickets into product area, category, urgency tier (P1-P4), RAG KB matches, and draft response.")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Raw Ticket Input")
        sample_choice = st.selectbox(
            "Load Sample Ticket",
            ["Custom Input", "Sample 1: DataBridge Pro Bulk Feature", "Sample 2: CloudSync Webhook Issue", "Sample 3: P1 Database Outage"]
        )

        default_subject = ""
        default_body = ""

        if sample_choice == "Sample 1: DataBridge Pro Bulk Feature":
            default_subject = "Request: bulk archive entries in DataBridge Pro Data Ingestion"
            default_body = "Currently DataBridge Pro only allows individual archive entries in the Data Ingestion module. As our usage has scaled to 116 users we urgently need bulk operations."
        elif sample_choice == "Sample 2: CloudSync Webhook Issue":
            default_subject = "Webhook from CloudSync not reaching Snowflake"
            default_body = "Our webhooks stopped delivering payload events to Snowflake integration. Error 404 reported on HTTP POST webhook endpoint."
        elif sample_choice == "Sample 3: P1 Database Outage":
            default_subject = "EMERGENCY: Complete database cluster offline in AnalyticsHub"
            default_body = "Our production AnalyticsHub cluster is down. All queries returning 500 Internal Server Error. 1,000 active users affected."

        subject_input = st.text_input("Ticket Subject", value=default_subject)
        body_input = st.text_area("Ticket Body", value=default_body, height=150)

        analyze_btn = st.button("🚀 Analyze & Triage Ticket", type="primary")

    with col2:
        st.subheader("AI Triage Output")
        if analyze_btn and subject_input and body_input:
            with st.spinner("Processing triage pipeline & RAG lookup..."):
                req = TriageRequest(subject=subject_input, body=body_input)
                result = triage_svc.triage_ticket(req)

                st.success("Triage Analysis Completed!")

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Product", result.product)
                m2.metric("Category", result.issue_category)
                m3.metric("Urgency Tier", result.urgency)
                m4.metric("Known Issue?", "Yes" if result.known_issue else "No")

                st.markdown(f"**Recommended Responder Team**: `{result.recommended_responder_team}`")
                st.markdown(f"**Reasoning**: {result.reasoning}")

                st.markdown("### Draft First Response")
                st.info(result.draft_first_response)

                if result.knowledge_base_matches:
                    st.markdown("### Relevant Knowledge Base Context (RAG)")
                    for kb in result.knowledge_base_matches:
                        with st.expander(f"📖 {kb.source} — Section: {kb.section} (Score: {kb.relevance_score})"):
                            st.write(kb.snippet)


# --- TAB 2: TAM ACCOUNT HEALTH BRIEF ---
with tab2:
    st.header("TAM Account Health Summarizer")
    st.markdown("Auto-generates a 3-section brief from account metadata and 90-day ticket history with verbatim quote justifications.")

    accounts = acc_repo.get_all()
    acc_options = {f"{a['account_id']} — {a['company']} ({a['health_status']})": a['account_id'] for a in accounts}

    selected_label = st.selectbox("Select Account", list(acc_options.keys()))
    selected_acc_id = acc_options[selected_label]

    generate_btn = st.button("📊 Generate Account Brief", type="primary")

    if generate_btn and selected_acc_id:
        with st.spinner(f"Synthesizing 90-day brief for {selected_acc_id}..."):
            brief = health_svc.generate_health_summary(selected_acc_id)

            st.success("Account Brief Generated Successfully!")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Company", brief.company)
            c2.metric("TAM", brief.tam_name)
            c3.metric("Plan Tier", brief.plan_tier)
            c4.metric("Health Status", brief.health_status)

            st.markdown("## 1. Executive Summary")
            st.write(brief.executive_summary)

            st.markdown("## 2. Open Risks & Flagged Issues")
            if brief.open_risks:
                for risk in brief.open_risks:
                    severity_color = "🔴" if risk.severity == "high" else ("🟠" if risk.severity == "medium" else "🟡")
                    st.markdown(f"#### {severity_color} {risk.risk_title} ({risk.severity.upper()})")
                    st.warning(f"💬 **Justification Quote**: *\"{risk.justification_quote}\"*")
                    st.caption(f"Source: `{risk.source}`")
            else:
                st.info("No open risk flags detected for this account.")

            st.markdown("## 3. Recommended Talking Points")
            for tp in brief.recommended_talking_points:
                st.markdown(f"- 📌 {tp}")
