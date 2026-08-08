from typing import Dict, List, Optional
from app.core.config import settings
from app.core.logging import logger
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import FAISSVectorStore


class KBRetriever:
    """Retriever service for product knowledge-base searches."""

    def __init__(
        self,
        vector_store: Optional[FAISSVectorStore] = None,
        embedding_service: Optional[EmbeddingService] = None
    ):
        self.vector_store = vector_store or FAISSVectorStore()
        self.embedding_service = embedding_service or EmbeddingService()

        # Attempt to load prebuilt vector store on initialization
        if not self.vector_store.index:
            self.vector_store.load()

    def search_kb(
        self,
        query: str,
        top_k: int = 3,
        min_relevance_score: float = 0.3
    ) -> List[Dict]:
        """
        Search KB documents for query.
        Returns a list of structured match objects:
        [
          {
            "source": "analyticshub.md",
            "document_title": "AnalyticsHub — Product Reference",
            "section": "Dashboard",
            "product_tag": "AnalyticsHub",
            "snippet": "...",
            "relevance_score": 0.85
          }
        ]
        """
        if not query or not query.strip():
            return []

        query_vector = self.embedding_service.embed_query(query)
        matches = self.vector_store.search(query_vector, top_k=top_k)

        results = []
        for meta, score in matches:
            if score >= min_relevance_score:
                results.append({
                    "source": meta.get("source_file", ""),
                    "document_title": meta.get("document_title", ""),
                    "section": meta.get("section", ""),
                    "product_tag": meta.get("product_tag", ""),
                    "snippet": meta.get("text", ""),
                    "relevance_score": round(score, 4)
                })

        logger.info(f"Retrieved {len(results)} relevant KB matches for query: '{query[:40]}...'")
        return results
