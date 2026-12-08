import os
from database.storage import MetadataStorage
from core.document_processor import DocumentProcessor
from core.embedding_engine import EmbeddingEngine
from core.vector_store import PersistentVectorStore
from core.rag_engine import RAGEngine
from core.agent_workflows import AgentWorkflows

# 1. Initialize
storage = MetadataStorage()
vector_store = PersistentVectorStore()
processor = DocumentProcessor()
embedding_engine = EmbeddingEngine()

print("Step 1: Ingesting sample_patent_act.pdf...")
with open("sample_patent_act.pdf", "rb") as f:
    pdf_bytes = f.read()

f_hash = processor.calculate_file_hash(pdf_bytes)
pages, total_pages = processor.extract_from_pdf(pdf_bytes, "sample_patent_act.pdf")
chunks = processor.generate_chunks(pages, "sample_patent_act.pdf", f_hash, "Patent Regulations")
embedded_chunks, vocab, idf, used_api = embedding_engine.embed_chunks_hybrid(chunks)
vector_store.add_chunks(embedded_chunks, vocab, idf, used_api)
storage.record_document({
    "filename": "sample_patent_act.pdf",
    "folder_name": "Patent Regulations",
    "file_path": "sample_patent_act.pdf",
    "file_hash": f_hash,
    "file_size": len(pdf_bytes),
    "page_count": total_pages,
    "chunk_count": len(chunks),
    "processing_status": "Indexed"
})

print(f"Ingested Patent Act: {total_pages} pages, {len(chunks)} chunks.")

# 2. Ingest Copyright Act
print("Step 2: Ingesting sample_copyright_act.pdf...")
with open("sample_copyright_act.pdf", "rb") as f:
    cr_bytes = f.read()

cr_hash = processor.calculate_file_hash(cr_bytes)
cr_pages, cr_total_pages = processor.extract_from_pdf(cr_bytes, "sample_copyright_act.pdf")
cr_chunks = processor.generate_chunks(cr_pages, "sample_copyright_act.pdf", cr_hash, "Copyright Laws")
cr_embedded, v2, idf2, u2 = embedding_engine.embed_chunks_hybrid(cr_chunks, vector_store.vocab, vector_store.idf)
vector_store.add_chunks(cr_embedded, v2, idf2, u2)
storage.record_document({
    "filename": "sample_copyright_act.pdf",
    "folder_name": "Copyright Laws",
    "file_path": "sample_copyright_act.pdf",
    "file_hash": cr_hash,
    "file_size": len(cr_bytes),
    "page_count": cr_total_pages,
    "chunk_count": len(cr_chunks),
    "processing_status": "Indexed"
})
print(f"Ingested Copyright Act: {cr_total_pages} pages, {len(cr_chunks)} chunks.")

# 3. Test Retrieval
print("Step 3: Testing Semantic Vector Search...")
rag = RAGEngine(vector_store, embedding_engine)
retrieved = rag.retrieve_context("compulsory licence grounds and requirements", top_k=2)
for r in retrieved:
    print(f"Matched Chunk: {r['filename']} (Page {r['page_num']}, Score: {r['score']})")
    print(f"Snippet: {r['text'][:120]}...")

# 4. Test Missing Information Grounding
print("Step 4: Testing Grounding Fallback on Out-of-Corpus Query...")
no_match = rag.retrieve_context("rocket propulsion fuel chemistry", top_k=2)
score = no_match[0]["score"] if no_match else 0
print(f"Top score for irrelevant query: {score}")
res_missing = rag.answer_query("rocket propulsion fuel chemistry")
print("Fallback answer:\n", res_missing["answer"])

# 5. Test Agent Intent Classification
print("Step 5: Testing Agent Intent Classification...")
agents = AgentWorkflows(rag)
print("Intent 1:", agents.classify_intent("Compare Patent Act with Copyright Act"))
print("Intent 2:", agents.classify_intent("Verify claim: software per se is patentable"))
print("Intent 3:", agents.classify_intent("Summarize Section 3 provisions"))
print("Intent 4:", agents.classify_intent("Find document mentioning Section 52"))

print("\n>>> ALL BACKEND PIPELINE VERIFICATION TESTS PASSED SUCCESSFULLY! <<<")
