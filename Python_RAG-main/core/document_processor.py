import os
import re
import hashlib
from typing import List, Dict, Any, Tuple, Optional
import pymupdf
from config import DEFAULT_CHUNK_SIZE, DEFAULT_CHUNK_OVERLAP, DOCS_DIR

class DocumentProcessor:
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    @staticmethod
    def calculate_file_hash(file_bytes: bytes) -> str:
        return hashlib.sha256(file_bytes).hexdigest()

    @staticmethod
    def clean_text(text: str) -> str:
        """Standardizes whitespace, strips non-printable characters and preserves structure."""
        if not text:
            return ""
        text = text.replace('\xa0', ' ').replace('\u2013', '-').replace('\u2014', '--')
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()

    def extract_from_pdf(self, file_bytes: bytes, filename: str) -> Tuple[List[Dict[str, Any]], int]:
        """
        Extracts text from PDF page by page using PyMuPDF while detecting chapters and sections.
        """
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
        pages = []
        total_pages = len(doc)

        for page_idx in range(total_pages):
            page = doc.load_page(page_idx)
            raw_text = page.get_text("text")
            cleaned = self.clean_text(raw_text)
            if cleaned:
                # Detect statutory headings if present
                sections_found = re.findall(r'(?:Section|Article|Clause|CHAPTER)\s+[0-9A-Za-z\(\)]+', cleaned, re.IGNORECASE)
                pages.append({
                    "page_num": page_idx + 1,
                    "text": cleaned,
                    "sections": list(set(sections_found))
                })
        doc.close()
        return pages, total_pages

    def generate_chunks(self, pages: List[Dict[str, Any]], filename: str, file_hash: str, folder_name: str) -> List[Dict[str, Any]]:
        """
        Structure-aware chunking: splits by natural statutory sections/paragraphs rather than raw character cuts,
        preserving headings, section labels, and whole provisions.
        """
        chunks = []
        chunk_idx = 0

        for page_info in pages:
            page_num = page_info["page_num"]
            page_text = page_info["text"]
            detected_sections = page_info.get("sections", [])

            # Split text by structural breaks (double line breaks or section headers)
            # e.g., "Section 3:", "CHAPTER II", etc.
            paragraphs = re.split(r'\n\s*\n|(?=(?:Section|Article|CHAPTER|Clause)\s+[0-9A-Za-z\(\)]+[:\-])', page_text)
            
            current_chunk_text = ""
            current_section = detected_sections[0] if detected_sections else ""

            for para in paragraphs:
                para_clean = para.strip()
                if not para_clean:
                    continue

                # Check if paragraph introduces a specific section
                sec_match = re.search(r'(?:Section|Article|Clause|CHAPTER)\s+[0-9A-Za-z\(\)]+', para_clean, re.IGNORECASE)
                if sec_match:
                    current_section = sec_match.group(0)

                # If adding paragraph exceeds chunk size and we already have content, store chunk
                if len(current_chunk_text) + len(para_clean) > self.chunk_size and len(current_chunk_text) >= 200:
                    chunk_id = f"{file_hash[:8]}_p{page_num}_c{chunk_idx}"
                    chunks.append({
                        "chunk_id": chunk_id,
                        "filename": filename,
                        "folder_name": folder_name,
                        "page_num": page_num,
                        "section": current_section,
                        "text": current_chunk_text.strip(),
                        "file_hash": file_hash
                    })
                    chunk_idx += 1
                    
                    # Apply overlap from the tail of previous text
                    overlap_chars = current_chunk_text[-self.chunk_overlap:] if len(current_chunk_text) > self.chunk_overlap else ""
                    current_chunk_text = overlap_chars + "\n" + para_clean
                else:
                    if current_chunk_text:
                        current_chunk_text += "\n\n" + para_clean
                    else:
                        current_chunk_text = para_clean

            # Append any remaining text for the page
            if current_chunk_text.strip() and len(current_chunk_text.strip()) > 30:
                chunk_id = f"{file_hash[:8]}_p{page_num}_c{chunk_idx}"
                chunks.append({
                    "chunk_id": chunk_id,
                    "filename": filename,
                    "folder_name": folder_name,
                    "page_num": page_num,
                    "section": current_section,
                    "text": current_chunk_text.strip(),
                    "file_hash": file_hash
                })
                chunk_idx += 1

        return chunks

    def save_document_file(self, filename: str, file_bytes: bytes, file_hash: str) -> str:
        """Saves physical copy of the document persistently."""
        safe_filename = f"{file_hash[:10]}_{re.sub(r'[^a-zA-Z0-9_.-]', '_', filename)}"
        file_path = DOCS_DIR / safe_filename
        with open(file_path, "wb") as f:
            f.write(file_bytes)
        return str(file_path)
