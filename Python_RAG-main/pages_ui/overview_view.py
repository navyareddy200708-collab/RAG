import streamlit as st

def render(storage, on_navigate):
    stats    = storage.get_stats()
    all_docs = storage.get_all_documents()
    convs    = storage.get_conversations()

    # ── HERO BANNER ─────────────────────────────────────────
    st.markdown("""
    <div class="overview-hero">
        <div class="overview-hero-eyebrow">IP-SAKTI Sahayak · Regulatory Intelligence Platform</div>
        <div class="overview-hero-title">Statutory Precision.<br>Zero Hallucination. Verifiable Citations.</div>
        <div class="overview-hero-desc">
            An advanced artificial intelligence knowledge assistant operating on closed-domain statutory retrieval, dense vector similarity, and multi-agent legal reasoning.
            Upload regulatory acts, ask complex legal questions, and receive structured, citation-grounded analysis.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── PRIMARY ACTION CONTROLS ─────────────────────────────
    c1, c2, _ = st.columns([1.5, 1.8, 3.5])
    with c1:
        if st.button("Ingest Documents", use_container_width=True, type="primary"):
            on_navigate("Document Upload")
    with c2:
        if st.button("Launch Research Assistant", use_container_width=True):
            on_navigate("AI Research Assistant")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # ── REAL TELEMETRY HUD METRIC CARDS ──────────────────────
    indexed_count = len([d for d in all_docs if d.get("processing_status") in ["Ready", "Indexed"]])
    total_pages   = stats.get("total_pages", 0)
    total_chunks  = stats.get("total_chunks", 0)
    total_convs   = stats.get("total_convs", 0)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Total Documents</div>
            <div class="stat-value">{stats.get('total_docs', 0)}</div>
            <div class="stat-sub">{indexed_count} indexed ready</div>
        </div>
        """, unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Parsed Pages</div>
            <div class="stat-value">{total_pages}</div>
            <div class="stat-sub">statutory pages</div>
        </div>
        """, unsafe_allow_html=True)

    with m3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Vector Chunks</div>
            <div class="stat-value">{total_chunks}</div>
            <div class="stat-sub">semantic passages</div>
        </div>
        """, unsafe_allow_html=True)

    with m4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Research Sessions</div>
            <div class="stat-value">{total_convs}</div>
            <div class="stat-sub">active inquiries</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # ── CAPABILITY MATRIX ───────────────────────────────────
    st.markdown("""
    <div class="page-hero-eyebrow" style="margin-bottom: 12px;">SYSTEM CAPABILITIES</div>
    <div class="capability-grid">
        <div class="capability-card">
            <div class="capability-name">Semantic Hybrid Retrieval</div>
            <div class="capability-desc">Dense vector search combined with statutory section and lexical boosting for maximum retrieval accuracy.</div>
        </div>
        <div class="capability-card">
            <div class="capability-name">Statutory Research Assistant</div>
            <div class="capability-desc">Structured statutory reasoning following professional legal memorandum formatting and formal prose.</div>
        </div>
        <div class="capability-card">
            <div class="capability-name">Document Analysis</div>
            <div class="capability-desc">Synthesize executive summaries, extract penal sections, or interpret complex defined legal doctrine.</div>
        </div>
        <div class="capability-card">
            <div class="capability-name">Comparative Evaluation</div>
            <div class="capability-desc">Cross-statutory benchmarking identifying divergence, penalties, and jurisdictional distinctions.</div>
        </div>
        <div class="capability-card">
            <div class="capability-name">Multi-Agent Pipelines</div>
            <div class="capability-desc">Autonomous workflows for targeted retrieval, regulatory research synthesis, and evidentiary verification.</div>
        </div>
        <div class="capability-card">
            <div class="capability-name">Grounded Citations</div>
            <div class="capability-desc">Every finding references the exact statutory document, page number, and original supporting excerpt.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # ── BOTTOM AUDIT & REPOSITORY PANELS ────────────────────
    col_docs, col_hist = st.columns([1.6, 1.4])

    with col_docs:
        st.markdown("""
        <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
            <div class="sakti-card-title">Indexed Document Corpus</div>
            <span class="badge badge-copper">ACTIVE REPERTOIRE</span>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            if not all_docs:
                st.markdown("""
                <div style="padding: 24px; text-align: center; color: var(--text-muted); font-size: 0.88rem;">
                    Knowledge base is empty. Upload regulatory PDFs to populate the repository.
                </div>
                """, unsafe_allow_html=True)
            else:
                for d in all_docs[:5]:
                    stat_cls = "badge-green" if d.get("processing_status") in ["Ready", "Indexed"] else "badge-amber"
                    date_str = d.get("upload_timestamp", "")[:10]
                    st.markdown(f"""
                    <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid var(--border-subtle);">
                        <div>
                            <div style="font-weight: 600; font-size: 0.88rem; color: var(--navy-900);">{d['filename']}</div>
                            <div style="font-family: var(--font-mono); font-size: 0.74rem; color: var(--text-muted); margin-top: 2px;">
                                {d['folder_name']} · {d['page_count']} Pages · {date_str}
                            </div>
                        </div>
                        <span class="badge {stat_cls}">{d['processing_status']}</span>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
            if st.button("Open Knowledge Library", key="ov_goto_lib", use_container_width=True):
                on_navigate("Knowledge Library")

    with col_hist:
        st.markdown("""
        <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
            <div class="sakti-card-title">Research Audit Ledger</div>
            <span class="badge badge-navy">QUERY SESSIONS</span>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            if not convs:
                st.markdown("""
                <div style="padding: 24px; text-align: center; color: var(--text-muted); font-size: 0.88rem;">
                    No research inquiries recorded yet. Start a session in the AI Research Assistant.
                </div>
                """, unsafe_allow_html=True)
            else:
                for c in convs[:5]:
                    msgs    = storage.get_messages(c["id"])
                    last_q  = (msgs[-1]["content"][:65] + "…") if msgs else "Session initialized"
                    ts_disp = c.get("last_updated", "")[:16].replace("T", " ")
                    st.markdown(f"""
                    <div style="padding: 10px 0; border-bottom: 1px solid var(--border-subtle);">
                        <div style="font-weight: 600; font-size: 0.88rem; color: var(--navy-900);">{c['title']}</div>
                        <div style="font-size: 0.82rem; color: var(--text-secondary); margin: 3px 0;">{last_q}</div>
                        <div style="font-family: var(--font-mono); font-size: 0.7rem; color: var(--text-muted);">{ts_disp}</div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
            if st.button("Open Research Assistant", key="ov_goto_chat", use_container_width=True):
                on_navigate("AI Research Assistant")
