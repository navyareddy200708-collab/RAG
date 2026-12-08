import streamlit as st

def render(storage):
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">INQUIRY LEDGER</div>
        <div class="page-hero-title">Research History &amp; Audit Trail</div>
        <div class="page-hero-desc">
            Review past research sessions, query timestamps, generated opinions, and retrieved statutory evidence.
        </div>
    </div>
    """, unsafe_allow_html=True)

    convs = storage.get_conversations()

    if not convs:
        st.info("No prior research sessions recorded. Engage with the AI Research Assistant to log sessions.")
        return

    st.markdown(f"**Total Research Sessions Recorded: {len(convs)}**")

    for conv in convs:
        c_id = conv["id"]
        messages = storage.get_messages(c_id)
        
        with st.expander(f"Session #{c_id} — {conv['title']} (Updated: {conv['last_updated']})"):
            c_head1, c_head2 = st.columns([3, 1])
            with c_head1:
                st.caption(f"Created: {conv['created_at']} | Total Exchanges: {len(messages)}")
            with c_head2:
                if st.button("Resume This Session", key=f"resume_{c_id}"):
                    st.session_state["active_conv_id"] = c_id
                    st.session_state["active_page"] = "AI Research Assistant"
                    st.rerun()

            st.markdown("<hr style='border: none; border-top: 1px solid var(--border-subtle);'>", unsafe_allow_html=True)

            if not messages:
                st.caption("No messages recorded in this session.")
            else:
                for m in messages:
                    if m["role"] == "user":
                        st.markdown(f"**User Question ({m['timestamp']}):**")
                        st.info(m["content"])
                    else:
                        st.markdown(f"**Sahayak Opinion ({m['timestamp']}) — Agent: `{m.get('agent_workflow', 'RAG')}`:**")
                        st.markdown(m["content"])
                        if m.get("sources"):
                            st.caption(f"Cited {len(m['sources'])} evidence source(s).")
                    st.markdown("<br>", unsafe_allow_html=True)

            if st.button("Delete Session", key=f"del_conv_{c_id}", type="secondary"):
                storage.delete_conversation(c_id)
                st.success(f"Deleted Session #{c_id}.")
                st.rerun()
