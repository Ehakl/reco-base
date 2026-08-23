import numpy as np
import logging

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = None

    def load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        except Exception as e:
            logger.warning(f"Failed to load embedding model: {e}")
            self._model = None

    def encode(self, text: str) -> np.ndarray:
        if not self._model:
            return np.zeros((384,), dtype=np.float32)
        embedding = self._model.encode(text)
        # Normalize the vector
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        return embedding

    def encode_batch(self, texts: list[str]) -> np.ndarray:
        if not self._model:
            return np.zeros((len(texts), 384), dtype=np.float32)
        embeddings = self._model.encode(texts)
        # Normalize vectors
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        embeddings = np.divide(embeddings, norms, out=np.zeros_like(embeddings), where=norms!=0)
        return embeddings

    def is_loaded(self) -> bool:
        return self._model is not None
