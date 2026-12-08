import streamlit as st

def render(storage, agent_workflows, on_navigate):
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">COMPARATIVE INTELLIGENCE</div>
        <div class="page-hero-title">Regulatory Document Comparison</div>
        <div class="page-hero-desc">
            Contrast statutory structures, rights granted, penalty thresholds, and regulatory compliance obligations across two distinct documents.
        </div>
    </div>
    """, unsafe_allow_html=True)

    all_docs  = storage.get_all_documents()
    doc_names = [d["filename"] for d in all_docs]

    if len(doc_names) < 2:
        st.markdown("""
        <div class="sakti-card" style="text-align: center; padding: 48px 24px;">
            <div style="font-size: 1.15rem; font-weight: 700; color: var(--navy-900); margin-bottom: 8px;">
                At Least Two Documents Required
            </div>
            <div style="font-size: 0.9rem; color: var(--text-secondary); max-width: 440px; margin: 0 auto 20px; line-height: 1.6;">
                Comparative legal analysis requires two distinct statutory instruments in the repository. Please upload an additional document to proceed.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Ingest Additional Document"):
            on_navigate("Document Upload")
        return

    # ── TARGET INSTRUMENT SELECTION ──────────────────────────
    st.markdown("""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">Comparative Targets</div>
        <span class="badge badge-copper">CROSS-INSTRUMENT ANALYSIS</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            doc_a = st.selectbox("Primary Document (Instrument A)", doc_names, index=0)
        with c2:
            default_b_idx = 1 if len(doc_names) > 1 else 0
            doc_b = st.selectbox("Benchmark Document (Instrument B)", doc_names, index=default_b_idx)

        comparison_focus = st.text_input(
            "Comparative Focus Area",
            value="Statutory penalties, filing deadlines, rights granted, and compliance mandates",
            help="Specify statutory themes to compare between the selected instruments."
        )

        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        compare_clicked = st.button("Generate Comparative Report", type="primary")

    if compare_clicked:
        if doc_a == doc_b:
            st.error("Please select two distinct documents for comparative evaluation.")
            return

        with st.spinner(f"Contrasting provisions between '{doc_a}' and '{doc_b}'…"):
            report = agent_workflows.run_direct_comparison(doc_a, doc_b, comparison_focus)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # ── REPORT OUTPUT ────────────────────────────────────
        st.markdown(f"""
        <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
            <div class="sakti-card-title">Comparative Findings Report</div>
            <span class="badge badge-green">EVALUATION COMPLETE</span>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(f"""
            <div style="display: flex; gap: 12px; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid var(--border-subtle);">
                <span class="badge badge-navy">Instrument A: {doc_a}</span>
                <span style="color: var(--text-muted); font-size: 0.85rem; align-self: center;">vs</span>
                <span class="badge badge-copper">Instrument B: {doc_b}</span>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(report["answer"])

            if report.get("sources"):
                chips = "".join([
                    f"<span class='badge badge-copper' style='margin-right: 6px; margin-top: 6px;'>"
                    f"Doc: {s['filename']} · P. {s['page_num']}</span>"
                    for s in report["sources"][:6]
                ])
                st.markdown(f"""
                <hr style='margin: 18px 0 12px 0; border: none; border-top: 1px solid var(--border-subtle);'>
                <div style='font-family: var(--font-mono); font-size: 0.7rem; font-weight: 700; color: var(--text-muted); margin-bottom: 6px;'>RETRIEVED STATUTORY CITATIONS</div>
                {chips}
                """, unsafe_allow_html=True)
