import streamlit as st

WORKFLOWS = [
    {
        "name":        "Statutory Document Retrieval",
        "key":         "DOCUMENT_RETRIEVAL",
        "purpose":     "Executes targeted semantic vector search to isolate exact statutory provisions, clauses, and sections.",
        "placeholder": "Enter specific legal keywords, section references, or statutory topics to retrieve…",
        "badge":       "RETRIEVAL"
    },
    {
        "name":        "Comprehensive Regulatory Research",
        "key":         "REGULATORY_RESEARCH",
        "purpose":     "Synthesizes multi-page statutory evidence into an authoritative, structured legal research memorandum.",
        "placeholder": "Enter an overarching regulatory inquiry, compliance question, or statutory doctrine…",
        "badge":       "RESEARCH"
    },
    {
        "name":        "Executive Document Summarization",
        "key":         "DOCUMENT_SUMMARIZATION",
        "purpose":     "Extracts an executive legal memorandum with sectional page citations, obligations, and penalties.",
        "placeholder": "Enter document title or specific subject area you wish to summarize…",
        "badge":       "SUMMARY"
    },
    {
        "name":        "Statutory Evidence Verification",
        "key":         "EVIDENCE_VERIFICATION",
        "purpose":     "Cross-examines legal assertions against the corpus and classifies them as Supported, Refuted, or Unverified.",
        "placeholder": "Enter a factual or legal assertion to verify against the statutory knowledge base…",
        "badge":       "VERIFICATION"
    }
]

def render(storage, agent_workflows):
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">AUTONOMOUS WORKFLOWS</div>
        <div class="page-hero-title">Multi-Agent Legal Pipelines</div>
        <div class="page-hero-desc">
            Deploy specialized autonomous workflows for targeted statutory retrieval, legal synthesis, executive summarization, and claim verification.
        </div>
    </div>
    """, unsafe_allow_html=True)

    wf_names = [w["name"] for w in WORKFLOWS]
    selected_name = st.selectbox("Select Agent Workflow", wf_names, index=0)
    active_wf = next(w for w in WORKFLOWS if w["name"] == selected_name)

    # ── WORKFLOW INPUT PANEL ─────────────────────────────────
    st.markdown(f"""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">{active_wf['name']}</div>
        <span class="badge badge-copper">{active_wf['badge']}</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(f"<div style='font-size: 0.88rem; color: var(--text-secondary); margin-bottom: 12px; line-height: 1.5;'>{active_wf['purpose']}</div>", unsafe_allow_html=True)
        query_input = st.text_area("Agent Directive / Inquiry", height=95, placeholder=active_wf["placeholder"])
        st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
        execute_clicked = st.button("Execute Autonomous Workflow", type="primary")

    if execute_clicked:
        if not query_input.strip():
            st.warning("Please provide input directives for the agent workflow.")
        else:
            with st.spinner(f"Executing {active_wf['badge']} workflow…"):
                result = agent_workflows.run_workflow(query_input.strip(), forced_workflow=active_wf["key"])

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

            # ── WORKFLOW RESULT ──────────────────────────────
            st.markdown(f"""
            <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
                <div class="sakti-card-title">Workflow Execution Output</div>
                <span class="badge badge-green">EXECUTION SUCCESS</span>
            </div>
            """, unsafe_allow_html=True)

            with st.container(border=True):
                rationale = result.get("rationale", "")
                if rationale:
                    st.markdown(f"""
                    <div style="background: var(--bg-elevated); border: 1px solid var(--border-subtle); padding: 10px 14px; border-radius: 4px; font-size: 0.84rem; color: var(--navy-800); margin-bottom: 16px;">
                        <strong>Execution Rationale:</strong> {rationale}
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown(result["answer"])

                if result.get("sources"):
                    chips = "".join([
                        f"<span class='badge badge-copper' style='margin-right: 6px; margin-top: 6px;'>"
                        f"Doc: {s['filename']} · P. {s['page_num']}</span>"
                        for s in result["sources"][:5]
                    ])
                    st.markdown(f"""
                    <hr style='margin: 18px 0 12px 0; border: none; border-top: 1px solid var(--border-subtle);'>
                    <div style='font-family: var(--font-mono); font-size: 0.7rem; font-weight: 700; color: var(--text-muted); margin-bottom: 6px;'>GROUNDING EVIDENCE PASSAGES</div>
                    {chips}
                    """, unsafe_allow_html=True)
