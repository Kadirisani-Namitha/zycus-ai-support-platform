import sys
import os

# Add root project directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.config import settings
from app.core.logging import logger, setup_logging
from app.rag.document_loader import KBDocumentLoader
from app.rag.chunker import MarkdownChunker
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import FAISSVectorStore


def main():
    setup_logging()
    logger.info("=== Starting Knowledge-Base Vector Index Build ===")

    loader = KBDocumentLoader()
    docs = loader.load_documents()
    if not docs:
        logger.error("No documents found to index.")
        sys.exit(1)

    chunker = MarkdownChunker()
    all_chunks = []
    for doc in docs:
        chunks = chunker.chunk_document(doc)
        all_chunks.extend(chunks)

    logger.info(f"Generated {len(all_chunks)} chunks from {len(docs)} markdown files.")

    embedding_service = EmbeddingService()
    texts = [c["text"] for c in all_chunks]
    
    logger.info("Computing embeddings for chunks...")
    embeddings = embedding_service.embed_texts(texts)

    vector_store = FAISSVectorStore()
    vector_store.build_index(embeddings, all_chunks)
    vector_store.save()

    logger.info("=== Knowledge-Base Index Build Completed Successfully ===")


if __name__ == "__main__":
    main()
