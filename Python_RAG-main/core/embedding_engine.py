import os
import math
import re
from typing import List, Dict, Any, Optional
import requests
import numpy as np

class EmbeddingEngine:
    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.openai.com/v1", model: str = "text-embedding-3-small"):
        self.api_key = api_key or os.getenv("EMBEDDING_API_KEY", "")
        self.base_url = (base_url or os.getenv("EMBEDDING_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple, fast legal-text tokenizer."""
        return re.findall(r'[a-zA-Z0-9_\-]+', text.lower())

    def _generate_dense_tfidf_vector(self, text: str, vocab: Dict[str, int], idf_dict: Dict[str, float]) -> List[float]:
        """Creates an L2-normalized TF-IDF vector over a fixed vocabulary."""
        tokens = self._tokenize(text)
        if not tokens:
            return [0.0] * len(vocab)
        
        # Term Frequency
        tf_counts: Dict[str, int] = {}
        for token in tokens:
            tf_counts[token] = tf_counts.get(token, 0) + 1
        
        total_tokens = len(tokens)
        vec = np.zeros(len(vocab), dtype=np.float32)

        for token, count in tf_counts.items():
            if token in vocab:
                idx = vocab[token]
                tf = count / total_tokens
                idf = idf_dict.get(token, 1.0)
                vec[idx] = tf * idf

        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()

    def generate_api_embeddings(self, texts: List[str]) -> Optional[List[List[float]]]:
        """Attempts to generate high-dimensional vectors via standard OpenAI-compatible Embedding API."""
        if not self.api_key:
            return None
        
        url = f"{self.base_url}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "input": texts,
            "model": self.model
        }
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=20)
            if resp.status_code == 200:
                data = resp.json()
                sorted_data = sorted(data["data"], key=lambda x: x["index"])
                return [item["embedding"] for item in sorted_data]
            else:
                return None
        except Exception:
            return None

    def embed_chunks_hybrid(self, chunks: List[Dict[str, Any]], existing_vocab: Optional[Dict[str, int]] = None, existing_idf: Optional[Dict[str, float]] = None) -> Tuple[List[Dict[str, Any]], Dict[str, int], Dict[str, float], bool]:
        """
        Embeds chunks. Uses API embeddings if configured and available,
        otherwise falls back to a deterministic, high-quality, lightweight TF-IDF semantic vector model.
        Returns: (chunks_with_embeddings, vocab, idf, used_api)
        """
        texts = [c["text"] for c in chunks]
        
        # 1. Try API if configured
        if self.api_key:
            api_vecs = self.generate_api_embeddings(texts)
            if api_vecs and len(api_vecs) == len(chunks):
                for idx, c in enumerate(chunks):
                    c["embedding"] = api_vecs[idx]
                    c["embed_type"] = "api_dense"
                return chunks, {}, {}, True

        # 2. Local Deterministic Semantic Vector Space
        # Build vocabulary across texts
        all_tokens = []
        doc_token_sets = []
        for text in texts:
            toks = set(self._tokenize(text))
            doc_token_sets.append(toks)
            all_tokens.extend(list(toks))

        # Merge with existing vocab if provided
        vocab = existing_vocab.copy() if existing_vocab else {}
        for token in all_tokens:
            if token not in vocab:
                vocab[token] = len(vocab)

        # Compute IDF
        total_docs = len(texts) + 1
        idf_dict = existing_idf.copy() if existing_idf else {}
        for token in vocab:
            if token not in idf_dict:
                df = sum(1 for doc_set in doc_token_sets if token in doc_set) + 1
                idf_dict[token] = math.log((total_docs + 1) / (df + 1)) + 1.0

        for c in chunks:
            c["embedding"] = self._generate_dense_tfidf_vector(c["text"], vocab, idf_dict)
            c["embed_type"] = "local_tfidf"

        return chunks, vocab, idf_dict, False

    def embed_query(self, query: str, vocab: Dict[str, int], idf_dict: Dict[str, float], used_api: bool) -> List[float]:
        """Embeds single user query matching the indexing modality."""
        if used_api and self.api_key:
            api_vecs = self.generate_api_embeddings([query])
            if api_vecs and len(api_vecs) > 0:
                return api_vecs[0]
        
        return self._generate_dense_tfidf_vector(query, vocab, idf_dict)
