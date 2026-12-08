import streamlit as st
from core.prompt_templates import (
    REGULATORY_QA_SYSTEM_PROMPT,
    REGULATORY_QA_USER_TEMPLATE,
    DOCUMENT_SUMMARIZATION_SYSTEM_PROMPT,
    DOCUMENT_SUMMARIZATION_USER_TEMPLATE,
    LEGAL_TERMINOLOGY_SYSTEM_PROMPT,
    LEGAL_TERMINOLOGY_USER_TEMPLATE,
    DOCUMENT_COMPARISON_SYSTEM_PROMPT,
    DOCUMENT_COMPARISON_USER_TEMPLATE,
    EVIDENCE_VERIFICATION_SYSTEM_PROMPT,
    EVIDENCE_VERIFICATION_USER_TEMPLATE
)

def render():
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">METHODOLOGY &amp; PROMPT ARCHITECTURE</div>
        <div class="page-hero-title">Prompt Engineering Showcase</div>
        <div class="page-hero-desc">
            Inspect the prompt design patterns, role instructions, few-shot structures, and anti-hallucination guardrails.
        </div>
    </div>
    """, unsafe_allow_html=True)

    templates = {
        "1. Regulatory QA & Grounded Answering": {
            "system": REGULATORY_QA_SYSTEM_PROMPT,
            "user": REGULATORY_QA_USER_TEMPLATE,
            "purpose": "Enforces strict document context boundaries with zero-citation fabrication rules."
        },
        "2. Document Summarization Memorandum": {
            "system": DOCUMENT_SUMMARIZATION_SYSTEM_PROMPT,
            "user": DOCUMENT_SUMMARIZATION_USER_TEMPLATE,
            "purpose": "Transforms raw passages into executive legal memorandums with sectional citations."
        },
        "3. Legal Terminology & Doctrinal Grounding": {
            "system": LEGAL_TERMINOLOGY_SYSTEM_PROMPT,
            "user": LEGAL_TERMINOLOGY_USER_TEMPLATE,
            "purpose": "Explains statutory doctrines purely based on their legislative definitions."
        },
        "4. Comparative Legal Analysis": {
            "system": DOCUMENT_COMPARISON_SYSTEM_PROMPT,
            "user": DOCUMENT_COMPARISON_USER_TEMPLATE,
            "purpose": "Multi-document synthesis comparing obligations and statutory conflicts."
        },
        "5. Evidence Verification & Fact Checking": {
            "system": EVIDENCE_VERIFICATION_SYSTEM_PROMPT,
            "user": EVIDENCE_VERIFICATION_USER_TEMPLATE,
            "purpose": "Strict cross-examination grading claims as SUPPORTED, REFUTED, or UNVERIFIED."
        }
    }

    selected = st.selectbox("Select Prompt Template Architecture to Inspect:", list(templates.keys()))
    t_data = templates[selected]

    st.markdown(f"**Objective & Purpose**: {t_data['purpose']}")

    col_sys, col_usr = st.columns(2)
    with col_sys:
        st.markdown("#### System Directive / Persona Guardrail")
        st.code(t_data["system"], language="markdown")
    with col_usr:
        st.markdown("#### User Template / Context Injection Schema")
        st.code(t_data["user"], language="markdown")

    st.markdown("<hr style='border: none; border-top: 1px solid var(--border-subtle);'>", unsafe_allow_html=True)
    st.markdown("### Technical Evaluation Notes on Prompt Engineering")
    st.markdown("""
        1. **Negative Constraints**: Prompts explicitly forbid speculative reasoning and mandate returning `"Information not found in the available knowledge base"` when facts are absent.
        2. **Provenance Formatting**: Strict citation formatting tags are embedded into the instructions.
        3. **Deterministic Variable Injection**: All context excerpts are cleanly isolated using delimiter bars (`---------------------`) to prevent prompt injection from document text.
    """)
