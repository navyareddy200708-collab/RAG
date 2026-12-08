import json
import os
import re
from typing import List, Dict, Any, Optional
import numpy as np
from config import VECTOR_INDEX_PATH

class PersistentVectorStore:
    def __init__(self, index_path=VECTOR_INDEX_PATH):
        self.index_path = str(index_path)
        self.chunks: List[Dict[str, Any]] = []
        self.vocab: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.used_api: bool = False
        self._load()

    def _load(self):
        if os.path.exists(self.index_path):
            try:
                with open(self.index_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.chunks = data.get("chunks", [])
                    self.vocab = data.get("vocab", {})
                    self.idf = data.get("idf", {})
                    self.used_api = data.get("used_api", False)
            except Exception as e:
                print(f"Warning loading vector index: {e}")
                self.chunks = []
                self.vocab = {}
                self.idf = {}
                self.used_api = False
        else:
            self.chunks = []
            self.vocab = {}
            self.idf = {}
            self.used_api = False

    def save(self):
        data = {
            "chunks": self.chunks,
            "vocab": self.vocab,
            "idf": self.idf,
            "used_api": self.used_api
        }
        with open(self.index_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    def add_chunks(self, new_chunks: List[Dict[str, Any]], vocab: Dict[str, int], idf: Dict[str, float], used_api: bool):
        existing_ids = {c["chunk_id"] for c in self.chunks}
        to_add = [c for c in new_chunks if c["chunk_id"] not in existing_ids]
        
        self.chunks.extend(to_add)
        self.vocab.update(vocab)
        self.idf.update(idf)
        self.used_api = used_api
        self.save()

    def remove_by_file_hash(self, file_hash: str):
        self.chunks = [c for c in self.chunks if c.get("file_hash") != file_hash]
        self.save()

    def clear(self):
        self.chunks = []
        self.vocab = {}
        self.idf = {}
        self.used_api = False
        if os.path.exists(self.index_path):
            os.remove(self.index_path)

    @staticmethod
    def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        if not vec_a or not vec_b:
            return 0.0
        min_len = min(len(vec_a), len(vec_b))
        if min_len == 0:
            return 0.0
        a = np.array(vec_a[:min_len], dtype=np.float32)
        b = np.array(vec_b[:min_len], dtype=np.float32)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))

    def search(self, query_vector: List[float], query_text: str = "", top_k: int = 5, folder_filter: Optional[str] = None, file_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Hybrid multi-stage search:
        1. Dense / TF-IDF Vector Cosine Similarity
        2. Exact Statutory Section & Keyword Boosting
        3. Diversity reranking (avoids 4 duplicates from the exact same page unless only 1 page exists)
        """
        if not self.chunks or not query_vector:
            return []

        candidates = self.chunks
        if folder_filter and folder_filter != "All Folders" and folder_filter != "All Categories":
            candidates = [c for c in candidates if c.get("folder_name") == folder_filter]
        if file_filter and file_filter != "All Documents" and file_filter != "All Indexed Documents" and file_filter != "All Uploaded Documents":
            candidates = [c for c in candidates if c.get("filename") == file_filter]

        if not candidates:
            return []

        # Extract specific statutory queries (e.g. "Section 3", "Section 84", "Chapter II")
        section_queries = re.findall(r'(?:section|article|clause|chapter)\s+[0-9a-z\(\)]+', query_text.lower())
        q_tokens = set(re.findall(r'[a-zA-Z0-9]+', query_text.lower()))

        scored_results = []
        for chunk in candidates:
            chunk_vec = chunk.get("embedding", [])
            cos_score = self.cosine_similarity(query_vector, chunk_vec)
            
            # Exact statutory boost
            chunk_text_lower = chunk.get("text", "").lower()
            section_boost = 0.0
            for sec_q in section_queries:
                if sec_q in chunk_text_lower or sec_q in chunk.get("section", "").lower():
                    section_boost += 0.35

            # Keyword lexical overlap boost
            overlap_count = sum(1 for tok in q_tokens if tok in chunk_text_lower)
            lexical_boost = min(0.20, overlap_count * 0.03)

            final_score = cos_score + section_boost + lexical_boost

            scored_results.append({
                "chunk_id": chunk.get("chunk_id"),
                "filename": chunk.get("filename"),
                "folder_name": chunk.get("folder_name"),
                "page_num": chunk.get("page_num"),
                "section": chunk.get("section", ""),
                "text": chunk.get("text"),
                "score": round(final_score, 4),
                "cos_score": round(cos_score, 4),
                "file_hash": chunk.get("file_hash")
            })

        # Sort descending by composite score
        scored_results.sort(key=lambda x: x["score"], reverse=True)

        # Source diversity filtering: ensure we pull from multiple pages/sections where available
        diverse_results = []
        seen_signatures = set()
        
        for item in scored_results:
            sig = (item["filename"], item["page_num"])
            # Allow at most 2 chunks per page unless pool is exhausted
            count_for_page = sum(1 for x in diverse_results if (x["filename"], x["page_num"]) == sig)
            if count_for_page < 2:
                diverse_results.append(item)
            if len(diverse_results) >= top_k:
                break

        if len(diverse_results) < top_k:
            # Backfill with remaining high scorers
            for item in scored_results:
                if item not in diverse_results:
                    diverse_results.append(item)
                if len(diverse_results) >= top_k:
                    break

        return diverse_results[:top_k]
