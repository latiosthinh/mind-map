"""Embedding generation for vector search."""

from typing import Optional
import json


class EmbeddingGenerator:
    """Generate embeddings for text content."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None
    
    @property
    def model(self):
        """Lazy load the embedding model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
            except ImportError:
                print("⚠️ sentence-transformers not installed. Using mock embeddings.")
                self._model = MockEmbedder()
        return self._model
    
    def embed(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        if isinstance(self.model, MockEmbedder):
            return self.model.encode(text)
        return self.model.encode(text).tolist()
    
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        if isinstance(self.model, MockEmbedder):
            return [self.model.encode(t) for t in texts]
        return self.model.encode(texts).tolist()
    
    @property
    def dimension(self) -> int:
        """Get the embedding dimension."""
        if isinstance(self.model, MockEmbedder):
            return 384
        return self.model.get_sentence_embedding_dimension()


class MockEmbedder:
    """Mock embedder for when sentence-transformers is not available."""
    
    def encode(self, text: str) -> list[float]:
        """Generate a deterministic mock embedding based on text hash."""
        import hashlib
        
        # Create deterministic pseudo-embedding from text
        hash_bytes = hashlib.sha256(text.encode()).digest()
        
        # Convert to 384 floats between -1 and 1
        embedding = []
        for i in range(384):
            byte_val = hash_bytes[i % len(hash_bytes)]
            embedding.append((byte_val / 255.0) * 2 - 1)
        
        return embedding


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Calculate cosine similarity between two vectors."""
    dot_product = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(x * x for x in b) ** 0.5
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
    
    return dot_product / (norm_a * norm_b)


# Global embedder instance
_embedder: Optional[EmbeddingGenerator] = None


def get_embedder() -> EmbeddingGenerator:
    """Get the global embedder instance."""
    global _embedder
    if _embedder is None:
        _embedder = EmbeddingGenerator()
    return _embedder
