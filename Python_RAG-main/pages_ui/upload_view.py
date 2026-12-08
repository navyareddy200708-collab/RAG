import streamlit as st
from core.document_processor import DocumentProcessor

def render(storage, vector_store, embedding_engine, on_navigate):
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">DOCUMENT INGESTION</div>
        <div class="page-hero-title">Upload &amp; Index Regulatory Instruments</div>
        <div class="page-hero-desc">
            Ingest statutory acts, gazette notifications, or regulatory guidelines.
            Documents undergo structure-aware extraction, semantic chunking, vector embedding, and index persistence.
        </div>
    </div>
    """, unsafe_allow_html=True)

    folders = storage.get_folders()

    # ── UPLOAD SPECIFICATION PANEL ───────────────────────────
    st.markdown("""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">Ingestion File Selector</div>
        <span class="badge badge-copper">PDF FORMAT ONLY</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        c_up, c_fld = st.columns([3, 1.2])
        with c_up:
            uploaded_files = st.file_uploader(
                "Upload Regulatory PDFs",
                type=["pdf"],
                accept_multiple_files=True,
                help="Only digitally-selectable PDFs supported. Max size: 25 MB per file."
            )
        with c_fld:
            target_folder = st.selectbox("Assign Category Folder", folders, index=0)

    # ── SELECTED FILES OVERVIEW ──────────────────────────────
    if uploaded_files:
        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
            <div class="sakti-card-title">Selected Files for Ingestion</div>
            <span class="badge badge-navy">{len(uploaded_files)} FILES</span>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            for f in uploaded_files:
                size_kb = f.size // 1024
                st.markdown(f"""
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid var(--border-subtle);">
                    <span style="font-weight: 600; font-size: 0.88rem; color: var(--navy-900);">{f.name}</span>
                    <span class="badge badge-navy">{size_kb} KB</span>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
            start_ingest = st.button("Start Ingestion and Vector Indexing", type="primary")

        if start_ingest:
            processor    = DocumentProcessor()
            progress_bar = st.progress(0)
            status_box   = st.empty()
            total        = len(uploaded_files)

            for idx, file in enumerate(uploaded_files):
                status_box.markdown(f"""
                <div style="background: var(--bg-elevated); border: 1px solid var(--border-subtle); padding: 14px 18px; border-radius: 6px; margin: 12px 0;">
                    <div style="font-weight: 700; color: var(--navy-900); font-size: 0.92rem; margin-bottom: 4px;">Processing: {file.name}</div>
                    <div style="font-family: var(--font-mono); font-size: 0.78rem; color: var(--text-secondary);">
                        1. PyMuPDF text extraction &nbsp;→&nbsp;
                        2. Structure-aware chunking &nbsp;→&nbsp;
                        3. Hybrid vector embedding &nbsp;→&nbsp;
                        4. SQLite metadata persistence
                    </div>
                </div>
                """, unsafe_allow_html=True)

                pdf_bytes = file.read()
                f_hash    = processor.calculate_file_hash(pdf_bytes)

                if storage.get_document_by_hash(f_hash):
                    st.warning(f"Document '{file.name}' already exists in repository. Skipping duplicate.")
                    progress_bar.progress((idx + 1) / total)
                    continue

                try:
                    pages, total_pages = processor.extract_from_pdf(pdf_bytes, file.name)
                    if not pages:
                        st.error(f"Cannot extract digital text from '{file.name}'. Ensure file is a digital PDF.")
                        continue

                    chunks = processor.generate_chunks(pages, file.name, f_hash, target_folder)
                    embedded_chunks, vocab, idf, used_api = embedding_engine.embed_chunks_hybrid(
                        chunks=chunks,
                        existing_vocab=vector_store.vocab,
                        existing_idf=vector_store.idf
                    )
                    vector_store.add_chunks(embedded_chunks, vocab, idf, used_api)
                    saved_path = processor.save_document_file(file.name, pdf_bytes, f_hash)

                    storage.record_document({
                        "filename":          file.name,
                        "folder_name":       target_folder,
                        "file_path":         saved_path,
                        "file_hash":         f_hash,
                        "file_size":         len(pdf_bytes),
                        "page_count":        total_pages,
                        "chunk_count":       len(chunks),
                        "processing_status": "Ready"
                    })

                    st.success(f"Indexed **{file.name}** ({total_pages} pages, {len(chunks)} chunks).")

                except Exception as e:
                    st.error(f"Error processing '{file.name}': {str(e)}")

                progress_bar.progress((idx + 1) / total)

            status_box.markdown("""
            <div style="background: #ECFDF5; border: 1px solid #A7F3D0; padding: 14px 18px; border-radius: 6px; margin: 12px 0;">
                <div style="font-weight: 700; color: #065F46; font-size: 0.92rem;">Ingestion Pipeline Complete</div>
                <div style="font-size: 0.82rem; color: #047857;">All valid files have been extracted, chunked, embedded, and registered in the corpus.</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
            if st.button("Proceed to Research Assistant", type="primary"):
                on_navigate("AI Research Assistant")
