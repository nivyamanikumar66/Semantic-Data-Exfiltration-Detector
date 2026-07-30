import os

# Avoid pulling TensorFlow/Keras when importing sentence-transformers (not needed for MiniLM)
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TF", "0")

from sentence_transformers import SentenceTransformer
import numpy as np
import json
import logging

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            logger.info(f"Loading SentenceTransformer model '{self.model_name}'...")
            # This loads the model locally (downloading it if not already cached)
            self._model = SentenceTransformer(self.model_name)
            logger.info("Model loaded successfully.")
        return self._model

    def get_embedding(self, text: str) -> list[float]:
        """Generate a list of floats representing the embedding of the input text."""
        if not text.strip():
            return []
        emb = self.model.encode(text)
        return emb.tolist()

    def cosine_similarity(self, emb1: list[float], emb2: list[float]) -> float:
        """Compute the cosine similarity between two embeddings."""
        if not emb1 or not emb2:
            return 0.0
        a = np.array(emb1)
        b = np.array(emb2)
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(dot_product / (norm_a * norm_b))

# Initialize a global/singleton embedding service
embedding_service = EmbeddingService()
