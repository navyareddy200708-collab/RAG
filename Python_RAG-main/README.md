# IP-SAKTI Sahayak — AI Regulatory & Knowledge Assistant

An academic, student-developed research platform engineered for intellectual property jurisprudence, statutory compliance, and legal analysis. Built with strict **RAG**, **Agentic AI workflows**, **Prompt Engineering**, and **Streamlit**.

---

## 🏛️ Project Architecture & Highlights

- **Visual Design**: Inspired by academic archives and digital research libraries. Built with an editorial aesthetic using the curated university palette:
  - Background: `#F7F5EF`
  - Paper: `#FFFFFF`
  - Midnight Navy: `#17243A`
  - Muted Sage: `#879783`
  - Burnt Orange: `#C77B4A`
  - Soft Grey: `#EAE8E1`
- **RAG & Vector Retrieval**:
  - PDF text extraction via **PyMuPDF** (`fitz`) with page-number tracking.
  - Chunking with customizable window length (600 chars) and overlap (100 chars).
  - Cosine similarity vector search over persistent local indices.
  - Optional dense embeddings via OpenAI-compatible API or zero-cost deterministic TF-IDF cosine vector space.
- **Strict Anti-Hallucination Policy**:
  - The model only formulates answers grounded in retrieved passages.
  - When evidence is absent, it responds with: *"Information not found in the available knowledge base."*
  - Zero fabricated citations. Every citation specifies document title and exact page numbers.
- **Agentic AI System**:
  - Autonomous intent classifier routing inquiries to 5 specialized agents:
    1. **Regulatory Research Agent**: Synthesizes statutory provisions into structured legal advice.
    2. **Document Retrieval Agent**: Isolates specific clauses, sections, and paragraphs.
    3. **Document Summarization Agent**: Formulates executive legal memorandums.
    4. **Document Comparison Agent**: Contrasts statutory mandates across multiple acts.
    5. **Evidence Verification Agent**: Fact-checks assertions (Graded as SUPPORTED, REFUTED, or UNVERIFIED).
- **Prompt Engineering Showcase**:
  - Dedicated academic inspection interface displaying the prompt templates, role definitions, negative constraints, and few-shot formatting.
- **Persistent Storage**:
  - SQLite database for documents, taxonomy, folders, and conversation history.
  - JSON persistent vector index surviving application reboots.

---

## 📂 Project Directory Structure

```text
IP_SAKTI_SAHAYAK/
├── app.py                      # Main Streamlit application and layout router
├── config.py                   # Central paths, color palette, and parameters
├── requirements.txt            # Minimal dependency definitions
├── README.md                   # Complete academic documentation & setup
├── .env.example                # Example environment variable file
├── test_pipeline.py            # Automated backend verification test script
├── assets/
│   └── styles.css              # Custom editorial stylesheet
├── database/
│   └── storage.py              # SQLite storage engine for metadata, folders, history
├── core/
│   ├── document_processor.py   # PyMuPDF extraction, cleaning, and chunking
│   ├── embedding_engine.py     # Deterministic vectorizer and API embedding client
│   ├── vector_store.py         # Persistent JSON cosine vector database
│   ├── rag_engine.py           # Grounded RAG orchestrator and LLM connector
│   ├── agent_workflows.py      # Autonomous intent router and specialized agents
│   └── prompt_templates.py     # Reusable prompt engineering architectures
├── pages_ui/
│   ├── overview_view.py        # Executive archive metrics and dashboard
│   ├── library_view.py         # Folder-based document catalog
│   ├── upload_view.py          # PDF ingestion and vector compiler
│   ├── assistant_view.py       # Conversational research workspace with citations
│   ├── agentic_view.py         # Autonomous intent router and multi-agent hub
│   ├── comparison_view.py      # Side-by-side comparative analysis agent
│   ├── prompts_view.py         # Prompt engineering inspection lab
│   ├── history_view.py         # Research session audit trail
│   └── settings_view.py        # API gateway, vector config, and maintenance
└── data/
    ├── documents/              # Stored physical PDF files
    ├── vectors/                # Persistent vector indices (index.json)
    └── metadata/               # SQLite database (sahayak_meta.db)
```

---

## 🚀 Getting Started

### 1. Requirements Installation

Ensure Python 3.10+ is installed:

```bash
pip install -r requirements.txt
```

### 2. Configure Environment / API Keys

Copy `.env.example` to `.env` or configure keys directly via the in-app **Settings & System** interface:

```bash
cp .env.example .env
```

Settings can also be modified live inside the web UI under the **Settings & System** module. The application supports any OpenAI-compatible API endpoint (OpenAI, Groq, OpenRouter, DeepSeek, or Gemini OpenAI compatibility mode).

*Note: If no API key is provided, the application runs fully in retrieval mode, showcasing all document processing, vector search, chunk citations, and folder management, while explicitly prompting for LLM credentials for generative synthesis.*

### 3. Launch the Application

```bash
streamlit run app.py
```

The application will be accessible at: `http://localhost:8501`.

---

## 🧪 Testing and Verification

Run the automated test pipeline to verify document processing, vector indexing, semantic search, and intent classification:

```bash
python test_pipeline.py
```
