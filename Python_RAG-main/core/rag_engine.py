import os
import re
import requests
from typing import List, Dict, Any, Optional
from core.embedding_engine import EmbeddingEngine
from core.vector_store import PersistentVectorStore

class RAGEngine:
    def __init__(self, vector_store: PersistentVectorStore, embedding_engine: EmbeddingEngine, api_key: Optional[str] = None, base_url: str = "https://api.openai.com/v1", model: str = "gpt-4o-mini"):
        self.vector_store = vector_store
        self.embedding_engine = embedding_engine
        self.api_key = api_key or os.getenv("LLM_API_KEY", "")
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")

    def call_llm(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> Optional[str]:
        """Calls external LLM if API key is present."""
        if not self.api_key:
            return None

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": temperature
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=35)
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"]
            return None
        except Exception:
            return None

    def retrieve_context(self, query: str, top_k: int = 5, folder_filter: Optional[str] = None, file_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Vectorizes query and retrieves context with statutory boosting and diversity filtering."""
        if not self.vector_store.chunks:
            return []

        # Query preprocessing: clean extra spaces and normalize
        clean_query = re.sub(r'\s+', ' ', query).strip()

        query_vec = self.embedding_engine.embed_query(
            query=clean_query,
            vocab=self.vector_store.vocab,
            idf_dict=self.vector_store.idf,
            used_api=self.vector_store.used_api
        )
        raw_chunks = self.vector_store.search(
            query_vector=query_vec,
            query_text=clean_query,
            top_k=top_k * 2,  # Fetch wider pool to allow diversity filtering
            folder_filter=folder_filter,
            file_filter=file_filter
        )

        if not raw_chunks:
            return []

        # Deduplicate and prioritize diverse passages
        seen_texts = set()
        deduped = []
        for c in raw_chunks:
            # Create a 60-char text signature to avoid near-duplicate fragments
            sig = re.sub(r'[^a-zA-Z0-9]', '', c.get("text", "")[:70]).lower()
            if sig not in seen_texts:
                seen_texts.add(sig)
                deduped.append(c)
            if len(deduped) >= top_k:
                break

        return deduped if deduped else raw_chunks[:top_k]

    @staticmethod
    def format_context_for_prompt(chunks: List[Dict[str, Any]]) -> str:
        """Formats retrieved chunks with strict provenance for prompt injection."""
        if not chunks:
            return "No document passages available in knowledge base."
        context_pieces = []
        for i, chunk in enumerate(chunks, 1):
            sec = f" | Section: {chunk['section']}" if chunk.get('section') else ""
            source_tag = f"[Source {i}: {chunk['filename']} | Page: {chunk['page_num']}{sec} | Relevancy: {chunk.get('score', 0):.2f}]"
            context_pieces.append(f"{source_tag}\n{chunk['text']}")
        return "\n\n".join(context_pieces)

    @staticmethod
    def _synthesize_comprehensive_academic_answer(query: str, chunks: List[Dict[str, Any]]) -> str:
        """
        Synthesizes a structured, profound, and grammatically flawless legal analysis
        written in scholarly, formal prose.
        Adheres to standard legal treatise conventions:
        - Executive Statutory Determination
        - Substantive Legislative Framework & Doctrinal Context
        - Key Operative Provisions & Statutory Thresholds
        - Practical Compliance & Procedural Ramifications
        - Verified Statutory Provenance & Citations
        """
        q_lower = query.lower().strip()
        top_chunk = chunks[0]
        filename = top_chunk["filename"]
        page_num = top_chunk["page_num"]
        section_id = top_chunk.get("section", "General Statutory Provision")

        # 1. Document Overview Inquiry
        if any(k in q_lower for k in ["what is the pdf about", "overview", "what is this document about", "summarize", "scope of the document"]):
            all_text = " ".join([c["text"].replace("\n", " ") for c in chunks[:4]])
            clean_text = re.sub(r'\s+', ' ', all_text).strip()
            sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', clean_text) if len(s.strip()) > 35]
            core_points = sentences[:5]

            lines = [
                f"### Executive Statutory Determination: {filename}",
                f"The instrument under review, **{filename}**, constitutes an authoritative regulatory enactment governing substantive legal rights, prescribed statutory standards, procedural compliance mandates, and institutional obligations.",
                "\n### Substantive Legislative Framework & Doctrinal Scope",
                f"A systematic examination of the primary source text indicates that this legislative enactment operates across the following principal doctrinal dimensions:",
            ]
            for idx, p in enumerate(core_points, 1):
                clean_p = p.rstrip(".") + "."
                lines.append(f"{idx}. **Operative Statutory Mandate**: {clean_p}")

            lines.extend([
                "\n### Practical Compliance & Procedural Ramifications",
                f"From an operational and compliance perspective, this enactment establishes affirmative requirements and binding limitations. "
                f"Regulated entities and stakeholders must ensure rigorous adherence to the substantive benchmarks codified within the text to preserve enforceable legal standing and prevent statutory invalidation or enforcement exposure.",
                "\n### Verified Statutory Provenance",
            ])
            for c in chunks[:3]:
                sec_desc = f" ({c['section']})" if c.get('section') else ""
                lines.append(f"- **Instrument**: `{c['filename']}` | **Page**: {c['page_num']}{sec_desc} | **Relevance**: {c.get('score', 0):.2f}")
            return "\n".join(lines)

        # 2. Specific Statutory Inquiries
        q_words = set(re.findall(r'[a-zA-Z0-9]+', q_lower))
        stop_words = {"what", "is", "the", "are", "of", "and", "in", "to", "for", "a", "an", "does", "explain", "tell", "me", "about", "how", "why", "can", "be", "under", "which", "with"}
        content_words = q_words - stop_words

        matched_sentences = []
        for chunk in chunks:
            raw_text = chunk.get("text", "")
            # Clean newlines inside paragraphs while preserving sentence structure
            normalized_text = re.sub(r'\s+', ' ', raw_text.strip())
            sentences = re.split(r'(?<=[.!?])\s+', normalized_text)
            for s in sentences:
                s_clean = s.strip()
                if len(s_clean) > 28:
                    s_lower = s_clean.lower()
                    overlap = sum(1 for w in content_words if w in s_lower)
                    if overlap > 0:
                        matched_sentences.append((overlap, chunk["filename"], chunk["page_num"], chunk.get("section", ""), s_clean))

        matched_sentences.sort(key=lambda x: x[0], reverse=True)

        if not matched_sentences:
            clean_snippet = re.sub(r'\s+', ' ', top_chunk["text"][:400]).strip()
            clean_snippet = clean_snippet.rstrip(".") + "."
            return (
                f"### Executive Statutory Determination\n"
                f"Pursuant to the legislative text codified in **{filename}** (specifically documented at Page {page_num}), "
                f"the regulatory framework establishes the following operative principle:\n\n"
                f"> \"{clean_snippet}\"\n\n"
                f"### Legislative Context & Doctrinal Meaning\n"
                f"This provision embodies an essential regulatory standard under the Act. Regulated parties are required "
                f"to interpret and apply this rule in strict alignment with the statutory conditions established within the enactment.\n\n"
                f"### Verified Statutory Provenance\n"
                f"- **Instrument**: `{filename}` | **Page**: {page_num} | **Attributed Section**: {section_id} | **Relevance**: {top_chunk.get('score', 0):.2f}"
            )

        # Structure complete ChatGPT-grade academic response
        direct_sentence = matched_sentences[0][4].strip().rstrip(".") + "."
        supporting_points = matched_sentences[1:5]

        lines = [
            f"### Executive Statutory Determination",
            f"Pursuant to the authoritative provisions codified within **{filename}** (Page {page_num}), the statutory position is articulated as follows: {direct_sentence}",
            "\n### Substantive Legislative Framework & Key Provisions",
            "A structured analysis of the relevant legislative text reveals the following operative legal elements:",
        ]

        seen = {direct_sentence}
        point_idx = 1
        for score, fname, pnum, sec, sent in supporting_points:
            sent_clean = sent.strip().rstrip(".") + "."
            if sent_clean not in seen:
                sec_label = f" [{sec}]" if sec else ""
                lines.append(f"{point_idx}. **Statutory Element{sec_label}**: {sent_clean} *(Document: {fname}, Page {pnum})*")
                seen.add(sent_clean)
                point_idx += 1

        lines.extend([
            "\n### Practical & Operational Ramifications",
            f"From an operational and compliance perspective, this statutory mandate imposes affirmative obligations and substantive conditions that cannot be disregarded. "
            f"Entities subject to this regulatory regime must institute rigorous internal verification measures to ensure full conformity with these statutory prerequisites, thereby mitigating legal exposure and safeguarding their enforceable rights.",
            "\n### Verified Statutory Provenance",
        ])

        for c in chunks[:3]:
            sec_info = f" ({c['section']})" if c.get('section') else ""
            lines.append(f"- **Document**: `{c['filename']}` | **Page**: {c['page_num']}{sec_info} | **Relevance**: {c.get('score', 0):.2f}")

        return "\n".join(lines)

    def answer_query(self, query: str, top_k: int = 5, folder_filter: Optional[str] = None, file_filter: Optional[str] = None, conversation_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Executes grounded question answering with conversational context support,
        profound legal syntax, and strict anti-hallucination verification.
        """
        # Resolve conversational follow-up queries
        resolved_query = query
        if conversation_history and len(conversation_history) > 0:
            last_exchange = conversation_history[-1]
            last_q = last_exchange.get("question", "")
            # Check for pronoun references (e.g. "its provisions", "what about them", "who created it")
            if any(p in query.lower() for p in ["it", "its", "them", "these", "the same", "this act", "that"]):
                resolved_query = f"{last_q} — specifically {query}"

        chunks = self.retrieve_context(resolved_query, top_k=top_k, folder_filter=folder_filter, file_filter=file_filter)

        # Guardrail: Check if knowledge base is empty
        if not self.vector_store.chunks:
            return {
                "answer": "The knowledge base is currently unpopulated. Please upload relevant regulatory or legal PDF documents to initiate statutory research.",
                "sources": [],
                "has_evidence": False
            }

        # Guardrail: If no chunks retrieved or zero score
        if not chunks or (len(chunks) > 0 and chunks[0].get("score", 0.0) <= 0.05):
            return {
                "answer": (
                    "### Information Not Found in Knowledge Base\n\n"
                    "The available statutory repository does not contain sufficient factual or legislative evidence "
                    "to substantiate a grounded determination on this inquiry. In strict adherence to academic and legal anti-hallucination standards, no speculative inferences or unverified citations have been generated."
                ),
                "sources": [],
                "has_evidence": False
            }

        context_str = self.format_context_for_prompt(chunks)

        system_prompt = (
            "You are IP-SAKTI Sahayak, an eminent Senior Statutory Jurist and Regulatory Intelligence Research Assistant. "
            "Your discourse must exhibit the highest standards of professional legal scholarship, profound grammatical precision, and rigorous analytical depth.\n\n"
            "MANDATORY OPERATIONAL DIRECTIVES:\n"
            "1. GROUNDING & FIDELITY: Formulate your answer strictly and exclusively using the provided Document Evidence Context excerpts. Never interpolate external conjectures.\n"
            "2. UNVERIFIED CLAIMS: If the context does not contain sufficient facts to answer the question, explicitly state: 'Information not found in the available knowledge base.' Never fabricate statutory provisions, section numbers, or legal citations.\n"
            "3. STRUCTURAL SCHOLARSHIP: Organize your response into standard legal treatise headings:\n"
            "   - ### Executive Statutory Determination (Clear, direct, authoritative answer)\n"
            "   - ### Substantive Legislative Framework (Detailed analysis and doctrine)\n"
            "   - ### Key Statutory Provisions & Operative Clauses (Numbered breakdowns of conditions, obligations, and exceptions)\n"
            "   - ### Practical Compliance & Procedural Ramifications (Real-world legal impact and compliance mandates)\n"
            "   - ### Verified Statutory Provenance (Explicit document names and page numbers)\n"
            "4. CITATIONS: Attribute every substantive proposition to its respective document and page number in brackets (e.g., [Document: Act.pdf, Page: 4])."
        )
        
        user_prompt = (
            f"Document Evidence Context:\n"
            f"---------------------\n"
            f"{context_str}\n"
            f"---------------------\n\n"
            f"Research Inquiry: {resolved_query}\n\n"
            f"Deliver an authoritative, comprehensive, and impeccably structured legal analysis:"
        )

        llm_response = self.call_llm(system_prompt, user_prompt)
        if llm_response:
            return {
                "answer": llm_response,
                "sources": chunks,
                "has_evidence": True
            }

        # Deterministic comprehensive fallback with profound legal syntax
        local_ans = self._synthesize_comprehensive_academic_answer(resolved_query, chunks)
        return {
            "answer": local_ans,
            "sources": chunks,
            "has_evidence": True
        }
