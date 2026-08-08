import pytest
from app.rag.document_loader import KBDocumentLoader
from app.rag.chunker import MarkdownChunker
from app.rag.vector_store import FAISSVectorStore
from app.rag.retriever import KBRetriever


def test_kb_document_loader():
    loader = KBDocumentLoader()
    docs = loader.load_documents()
    assert len(docs) == 9

    doc_names = [d["file_name"] for d in docs]
    assert "analyticshub.md" in doc_names
    assert "authentication-sso.md" in doc_names


def test_markdown_chunker():
    chunker = MarkdownChunker(max_chunk_words=300)
    sample_doc = {
        "file_name": "sample.md",
        "title": "Sample Product",
        "content": "# Sample Product\n## Overview\nThis is a sample overview.\n## Configuration\nThis is configuration."
    }

    chunks = chunker.chunk_document(sample_doc)
    assert len(chunks) >= 2
    sections = [c["section"] for c in chunks]
    assert "Overview" in sections or "Sample Product" in sections
    assert "Configuration" in sections


def test_faiss_vector_store_load_and_search():
    store = FAISSVectorStore()
    loaded = store.load()
    assert loaded is True
    assert store.index is not None
    assert store.index.ntotal == 106


def test_kb_retriever():
    retriever = KBRetriever()
    results = retriever.search_kb("SSO authentication failure", top_k=3, min_relevance_score=-1.0)
    assert len(results) > 0
    assert "source" in results[0]
    assert "snippet" in results[0]
