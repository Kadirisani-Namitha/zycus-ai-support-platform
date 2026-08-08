from typing import List
import numpy as np
from openai import OpenAI
from app.core.config import settings
from app.core.logging import logger


class EmbeddingService:
    """Service to generate embeddings via OpenAI API or deterministic fallback for testing."""

    def __init__(self, api_key: str = "", model_name: str = ""):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self._client = None
        
        if self.api_key:
            try:
                self._client = OpenAI(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Could not initialize OpenAI client: {e}")

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Generate embedding vectors for a list of texts.
        Returns a float32 numpy array of shape (N, D).
        """
        if not texts:
            return np.empty((0, 1536), dtype=np.float32)

        if self._client and self.api_key:
            try:
                response = self._client.embeddings.create(
                    model=self.model_name,
                    input=texts
                )
                embeddings = [data.embedding for data in response.data]
                arr = np.array(embeddings, dtype=np.float32)
                # Normalize L2 norm for cosine similarity
                norms = np.linalg.norm(arr, axis=1, keepdims=True)
                norms[norms == 0] = 1.0
                return arr / norms
            except Exception as e:
                logger.error(f"OpenAI embedding call failed: {e}. Falling back to deterministic embeddings.")

        # Fallback deterministic pseudo-embeddings (for offline testing / missing key)
        logger.warning("Using mock deterministic embedding generator.")
        return self._generate_mock_embeddings(texts)

    def embed_query(self, query: str) -> np.ndarray:
        """Generate embedding vector for a single search query."""
        arr = self.embed_texts([query])
        return arr[0] if len(arr) > 0 else np.zeros((1536,), dtype=np.float32)

    def _generate_mock_embeddings(self, texts: List[str], dim: int = 1536) -> np.ndarray:
        """Generates reproducible mock embedding vectors based on text hashes."""
        vectors = []
        for text in texts:
            # Seed rng with text hash for determinism
            seed = sum(ord(c) for c in text) % (2**32)
            rng = np.random.RandomState(seed)
            v = rng.randn(dim).astype(np.float32)
            v = v / np.linalg.norm(v)
            vectors.append(v)
        return np.array(vectors, dtype=np.float32)
