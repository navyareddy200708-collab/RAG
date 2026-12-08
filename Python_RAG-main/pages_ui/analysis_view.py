import streamlit as st

def render(storage, agent_workflows, on_navigate):
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">DOCUMENT ANALYSIS</div>
        <div class="page-hero-title">Statutory Document Intelligence</div>
        <div class="page-hero-desc">
            Select an indexed legal document to synthesize an executive legal summary, extract primary statutory provisions, or interpret technical terminology.
        </div>
    </div>
    """, unsafe_allow_html=True)

    docs = storage.get_all_documents()
    if not docs:
        st.markdown("""
        <div class="sakti-card" style="text-align: center; padding: 48px 24px;">
            <div style="font-size: 1.15rem; font-weight: 700; color: var(--navy-900); margin-bottom: 8px;">
                No Documents Available for Analysis
            </div>
            <div style="font-size: 0.9rem; color: var(--text-secondary); max-width: 440px; margin: 0 auto 20px; line-height: 1.6;">
                Please upload at least one regulatory or statutory PDF to conduct automated analysis.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Upload Documents Now", type="primary"):
            on_navigate("Document Upload")
        return

    doc_names = [d["filename"] for d in docs]

    # ── CONFIGURATION PANEL ──────────────────────────────────
    st.markdown("""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">Analysis Parameters</div>
        <span class="badge badge-copper">TARGET INSTRUMENT</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            target_doc = st.selectbox("Target Document", doc_names, index=0)
        with c2:
            ANALYSIS_OPTS = {
                "Executive Legal Summary":       "DOCUMENT_SUMMARIZATION",
                "Statutory Section Extraction":  "DOCUMENT_RETRIEVAL",
                "Explain Defined Terminology":    "TERMINOLOGY_EXPLANATION"
            }
            analysis_label = st.selectbox("Analysis Operation", list(ANALYSIS_OPTS.keys()), index=0)

        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        run_clicked = st.button("Run Document Analysis", type="primary")

    if run_clicked:
        wf_key = ANALYSIS_OPTS[analysis_label]
        queries = {
            "Executive Legal Summary":       f"Provide an executive legal summary and scope of {target_doc}",
            "Statutory Section Extraction":  f"Extract primary statutory sections, rights, and penalties in {target_doc}",
            "Explain Defined Terminology":    f"Explain key legal doctrines and definitions in {target_doc}"
        }
        query = queries[analysis_label]

        with st.spinner(f"Executing {analysis_label} on '{target_doc}'…"):
            res = agent_workflows.run_workflow(query=query, forced_workflow=wf_key, file_filter=target_doc)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # ── OUTPUT DISPLAY ───────────────────────────────────
        st.markdown(f"""
        <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
            <div class="sakti-card-title">{analysis_label} · {target_doc}</div>
            <span class="badge badge-green">ANALYSIS COMPLETE</span>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(res["answer"])

            if res.get("sources"):
                chips = "".join([
                    f"<span class='badge badge-copper' style='margin-right: 6px; margin-top: 6px;'>"
                    f"Doc: {s['filename']} · P. {s['page_num']}</span>"
                    for s in res["sources"][:5]
                ])
                st.markdown(f"""
                <hr style='margin: 18px 0 12px 0; border: none; border-top: 1px solid var(--border-subtle);'>
                <div style='font-family: var(--font-mono); font-size: 0.7rem; font-weight: 700; color: var(--text-muted); margin-bottom: 6px;'>SUPPORTING STATUTORY CITATIONS</div>
                {chips}
                """, unsafe_allow_html=True)
