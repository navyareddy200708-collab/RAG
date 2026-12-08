import streamlit as st
import re

def render(storage, rag_engine, on_navigate):
    docs = storage.get_all_documents()

    # ── PAGE HEADER ─────────────────────────────────────────
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">RESEARCH ASSISTANT</div>
        <div class="page-hero-title">Legal &amp; Regulatory Workspace</div>
        <div class="page-hero-desc">
            Submit regulatory inquiries, statutory clause explanations, or compliance questions.
            The assistant retrieves authoritative statutory passages and generates structured, cited legal analysis.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not docs:
        st.markdown("""
        <div class="sakti-card" style="text-align: center; padding: 48px 24px;">
            <div style="font-size: 1.15rem; font-weight: 700; color: var(--navy-900); margin-bottom: 8px;">
                Knowledge Library is Empty
            </div>
            <div style="font-size: 0.9rem; color: var(--text-secondary); max-width: 440px; margin: 0 auto 20px; line-height: 1.6;">
                The AI Research Assistant operates on a strictly closed domain. Please upload at least one regulatory PDF to begin research.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Ingest Documents Now", type="primary"):
            on_navigate("Document Upload")
        return

    # ── TOP SCOPE CONTROLS ──────────────────────────────────
    c_scope, c_clear, c_up = st.columns([3.2, 1.0, 1.0])
    with c_scope:
        doc_options = ["All Indexed Documents"] + [d["filename"] for d in docs]
        active_scope = st.selectbox("Focus Scope", doc_options, label_visibility="collapsed")
    with c_clear:
        if st.button("Clear Session", use_container_width=True):
            st.session_state["chat_history"] = []
            st.rerun()
    with c_up:
        if st.button("Upload Docs", use_container_width=True):
            on_navigate("Document Upload")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # ── TWO COLUMN RESEARCH LAYOUT ──────────────────────────
    col_chat, col_evidence = st.columns([2.1, 1.1])

    with col_chat:
        chat_history = st.session_state.get("chat_history", [])

        # Empty state with prompt guidance
        if not chat_history:
            with st.container(border=True):
                st.markdown("<div style='font-weight: 700; font-size: 0.94rem; color: #0F172A; margin-bottom: 4px;'>Statutory Research Guidance</div>", unsafe_allow_html=True)
                st.caption("Closed-domain grounding against indexed legislative documents")
                st.markdown("<div style='font-size: 0.88rem; color: #334155; margin: 8px 0 14px 0;'>The assistant formulates profound statutory analyses grounded strictly in your uploaded regulatory instruments. Representative inquiries include:</div>", unsafe_allow_html=True)

                sample_prompts = [
                    "What is the statutory purpose and primary scope of the Act?",
                    "Summarize the criteria, exceptions, and grounds for compulsory licensing.",
                    "What are the prescribed penalties and compliance timelines under the Act?",
                    "Explain what Section 3 establishes regarding patentability exclusions."
                ]
                for sp in sample_prompts:
                    st.markdown(f"<div style='background: #F8FAFC; border: 1px solid #E2E8F0; padding: 9px 14px; border-radius: 4px; font-size: 0.85rem; color: #1E293B; margin-bottom: 6px;'>{sp}</div>", unsafe_allow_html=True)

        # Render conversation exchanges using native chat_message for pristine formatting
        for item in chat_history:
            with st.chat_message("user"):
                st.markdown(f"**Research Inquiry:** {item['question']}")

            with st.chat_message("assistant"):
                st.markdown(item["answer"])

                if item.get("sources"):
                    chips = "".join([
                        f"<span class='badge badge-copper' style='margin-right: 6px; margin-top: 6px;'>"
                        f"Doc: {s['filename']} · P. {s['page_num']}</span>"
                        for s in item["sources"][:4]
                    ])
                    st.markdown(f"<div style='margin-top: 14px;'>{chips}</div>", unsafe_allow_html=True)

        # Chat input bar
        user_query = st.chat_input("Enter statutory query, legal clause to interpret, or research question…")
        if user_query:
            target_filter = None if active_scope == "All Indexed Documents" else active_scope
            with st.spinner("Executing semantic retrieval and formulating statutory analysis…"):
                ans_data = rag_engine.answer_query(
                    query=user_query,
                    top_k=4,
                    file_filter=target_filter,
                    conversation_history=st.session_state.get("chat_history", [])
                )
                st.session_state["chat_history"].append({
                    "question": user_query,
                    "answer":   ans_data["answer"],
                    "sources":  ans_data.get("sources", [])
                })

                # Persist to SQLite
                convs = storage.get_conversations()
                c_id  = convs[0]["id"] if convs else storage.create_conversation("Research Discourse")
                storage.add_message(c_id, "user", user_query)
                storage.add_message(c_id, "assistant", ans_data["answer"], sources=ans_data.get("sources", []))

            st.rerun()

    # ── EVIDENCE PANEL (100% NATIVE STREAMLIT CONTAINERS, NO RAW HTML LEAKS) ──
    with col_evidence:
        with st.container(border=True):
            st.markdown("<div style='font-weight: 700; font-size: 0.94rem; color: #0F172A; margin-bottom: 2px;'>Retrieved Passages</div>", unsafe_allow_html=True)
            st.caption("Evidence audit trail from primary statutory texts")
            st.markdown("<hr style='margin: 8px 0 12px 0; border: none; border-top: 1px solid #E2E8F0;'>", unsafe_allow_html=True)

            last_item = next(
                (m for m in reversed(st.session_state.get("chat_history", [])) if m.get("sources")),
                None
            )

            if last_item and last_item.get("sources"):
                for idx, s in enumerate(last_item["sources"], 1):
                    clean_text = re.sub(r'\s+', ' ', s.get("text", "")).strip()[:240]
                    with st.container(border=True):
                        st.markdown(f"<span style='font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; color: #C97B45;'>CITATION #{idx} · {s['filename']} · P. {s['page_num']}</span>", unsafe_allow_html=True)
                        st.markdown(f"> *\"{clean_text}…\"*")
            else:
                st.info("Submit a research query to inspect the retrieved statutory source passages.")
