import json
import os
from typing import Dict, List, Tuple
import faiss
import numpy as np
from app.core.config import settings
from app.core.logging import logger


class FAISSVectorStore:
    """FAISS vector database wrapper for storing and querying KB chunks."""

    def __init__(self, index_dir: str = ""):
        self.index_dir = index_dir or settings.FAISS_INDEX_PATH
        self.index_file = os.path.join(self.index_dir, "index.faiss")
        self.metadata_file = os.path.join(self.index_dir, "metadata.json")
        
        self.index: faiss.Index = None
        self.chunks_metadata: List[Dict] = []
        self.dimension: int = 1536

    def build_index(self, embeddings: np.ndarray, metadata: List[Dict]) -> None:
        """Build FAISS index from embeddings matrix and metadata list."""
        if len(embeddings) == 0:
            logger.warning("Empty embeddings passed to build_index.")
            return

        self.dimension = embeddings.shape[1]
        
        # Use Inner Product (Cosine similarity on normalized vectors)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.index.add(embeddings)
        self.chunks_metadata = metadata

        logger.info(f"Built FAISS index with {self.index.ntotal} vectors (dim={self.dimension}).")

    def save(self, index_dir: str = "") -> None:
        """Persist FAISS index and metadata JSON to disk."""
        target_dir = index_dir or self.index_dir
        os.makedirs(target_dir, exist_ok=True)

        idx_path = os.path.join(target_dir, "index.faiss")
        meta_path = os.path.join(target_dir, "metadata.json")

        if self.index is not None:
            faiss.write_index(self.index, idx_path)

        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(self.chunks_metadata, f, indent=2)

        logger.info(f"Saved FAISS index to {idx_path} and metadata to {meta_path}")

    def load(self, index_dir: str = "") -> bool:
        """Load FAISS index and metadata from disk."""
        target_dir = index_dir or self.index_dir
        idx_path = os.path.join(target_dir, "index.faiss")
        meta_path = os.path.join(target_dir, "metadata.json")

        if not os.path.exists(idx_path) or not os.path.exists(meta_path):
            logger.warning(f"FAISS index files not found in {target_dir}")
            return False

        try:
            self.index = faiss.read_index(idx_path)
            with open(meta_path, "r", encoding="utf-8") as f:
                self.chunks_metadata = json.load(f)

            self.dimension = self.index.d
            logger.info(f"Successfully loaded FAISS index with {self.index.ntotal} items from {target_dir}")
            return True
        except Exception as e:
            logger.error(f"Failed to load FAISS index from {target_dir}: {e}")
            return False

    def search(self, query_vector: np.ndarray, top_k: int = 3) -> List[Tuple[Dict, float]]:
        """
        Search vector store for top_k nearest neighbors.
        Returns list of (metadata_dict, similarity_score).
        """
        if self.index is None or self.index.ntotal == 0:
            logger.warning("Search called on uninitialized or empty FAISS index.")
            return []

        # Ensure 2D array shape (1, D)
        if query_vector.ndim == 1:
            query_vector = np.expand_dims(query_vector, axis=0)

        scores, indices = self.index.search(query_vector, top_k)

        results = []
        for i in range(len(indices[0])):
            idx = indices[0][i]
            score = float(scores[0][i])
            if idx >= 0 and idx < len(self.chunks_metadata):
                meta = self.chunks_metadata[idx]
                results.append((meta, score))

        return results
