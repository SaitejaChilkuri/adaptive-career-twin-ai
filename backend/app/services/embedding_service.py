from sentence_transformers import SentenceTransformer
import numpy as np
from app.core.config import settings

class EmbeddingService:
    def __init__(self):
        print(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)

    def get_embedding(self, text: str) -> list[float]:
        # Generate the embedding and convert it to a python list
        embedding = self.model.encode(text)
        return embedding.tolist()
        
    def cosine_similarity(self, vec1: list[float], vec2: list[float]) -> float:
        v1 = np.array(vec1)
        v2 = np.array(vec2)
        return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

embedding_service = EmbeddingService()
