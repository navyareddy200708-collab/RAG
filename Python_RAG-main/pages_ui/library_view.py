import streamlit as st
import os

def render(storage, vector_store, on_navigate):
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">KNOWLEDGE LIBRARY</div>
        <div class="page-hero-title">Document Repository</div>
        <div class="page-hero-desc">
            Organize, search, and audit all statutory instruments, regulatory acts, and gazette notifications stored in your repository.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── ACTION BAR ──────────────────────────────────────────
    c_srch, c_fld, c_add, c_up = st.columns([2.5, 1.6, 1.0, 1.0])
    with c_srch:
        search_query = st.text_input("Filter Documents", placeholder="Filter by filename or category…", label_visibility="collapsed")
    with c_fld:
        new_folder = st.text_input("New Folder Name", placeholder="Enter folder name…", label_visibility="collapsed")
    with c_add:
        if st.button("Add Folder", use_container_width=True):
            if new_folder.strip():
                if storage.add_folder(new_folder.strip()):
                    st.success(f"Created category '{new_folder.strip()}'.")
                    st.rerun()
                else:
                    st.warning("Category already exists.")
    with c_up:
        if st.button("Upload Docs", use_container_width=True, type="primary"):
            on_navigate("Document Upload")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # ── CATEGORY FILTER ─────────────────────────────────────
    folders  = storage.get_folders()
    cat_list = ["All Categories"] + folders
    sel_cat  = st.selectbox("Category Scope", cat_list, index=0)

    # Query Documents
    folder_filter = None if sel_cat == "All Categories" else sel_cat
    documents = storage.get_all_documents(folder_name=folder_filter)

    if search_query.strip():
        q = search_query.lower()
        documents = [d for d in documents if q in d["filename"].lower() or q in d["folder_name"].lower()]

    # ── DOCUMENT TABLE WITH PERFECT COLUMN ALIGNMENT ────────
    col_widths = [3.5, 1.8, 0.8, 1.3, 1.1, 1.0]

    # Header Row
    h_col1, h_col2, h_col3, h_col4, h_col5, h_col6 = st.columns(col_widths)
    with h_col1: st.markdown("<span style='font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase;'>Document Name</span>", unsafe_allow_html=True)
    with h_col2: st.markdown("<span style='font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase;'>Category</span>", unsafe_allow_html=True)
    with h_col3: st.markdown("<span style='font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase;'>Pages</span>", unsafe_allow_html=True)
    with h_col4: st.markdown("<span style='font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase;'>Uploaded</span>", unsafe_allow_html=True)
    with h_col5: st.markdown("<span style='font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase;'>Status</span>", unsafe_allow_html=True)
    with h_col6: st.markdown("<span style='font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase; display: block; text-align: right;'>Action</span>", unsafe_allow_html=True)

    st.markdown("<hr style='margin: 8px 0 14px 0; border: none; border-top: 1px solid var(--border-subtle);'>", unsafe_allow_html=True)

    if not documents:
        st.markdown("""
        <div style="text-align: center; padding: 40px 16px; color: var(--text-muted); font-size: 0.9rem;">
            No regulatory documents found matching current filter criteria.
        </div>
        """, unsafe_allow_html=True)
    else:
        for doc in documents:
            stat_cls = "badge-green" if doc.get("processing_status") in ["Ready", "Indexed"] else "badge-amber"
            d_col1, d_col2, d_col3, d_col4, d_col5, d_col6 = st.columns(col_widths)

            with d_col1:
                st.markdown(f"<div style='font-weight: 600; font-size: 0.9rem; color: var(--navy-900); padding-top: 6px;'>{doc['filename']}</div>", unsafe_allow_html=True)
            with d_col2:
                st.markdown(f"<div style='font-size: 0.85rem; color: var(--text-secondary); padding-top: 8px;'>{doc['folder_name']}</div>", unsafe_allow_html=True)
            with d_col3:
                st.markdown(f"<div style='font-family: var(--font-mono); font-size: 0.82rem; color: var(--navy-700); padding-top: 8px;'>{doc['page_count']} Pages</div>", unsafe_allow_html=True)
            with d_col4:
                date_str = doc.get("upload_timestamp", "")[:10]
                st.markdown(f"<div style='font-family: var(--font-mono); font-size: 0.78rem; color: var(--text-muted); padding-top: 8px;'>{date_str}</div>", unsafe_allow_html=True)
            with d_col5:
                st.markdown(f"<div style='padding-top: 6px;'><span class='badge {stat_cls}'>{doc['processing_status']}</span></div>", unsafe_allow_html=True)
            with d_col6:
                if st.button("Delete", key=f"del_{doc['id']}", type="secondary", use_container_width=True):
                    f_hash = storage.delete_document(doc["id"])
                    if f_hash:
                        vector_store.remove_by_file_hash(f_hash)
                        if os.path.exists(doc.get("file_path", "")):
                            try:
                                os.remove(doc["file_path"])
                            except Exception:
                                pass
                    st.success(f"Deleted '{doc['filename']}'.")
                    st.rerun()

            st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid var(--border-subtle);'>", unsafe_allow_html=True)

    st.markdown(f"""
    <div style="font-family: var(--font-mono); font-size: 0.72rem; color: var(--text-muted); margin-top: 10px;">
        Showing {len(documents)} document(s) in repository
    </div>
    """, unsafe_allow_html=True)
