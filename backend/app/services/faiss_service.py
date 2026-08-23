import faiss
import numpy as np
import pickle
import io

class FAISSService:
    def __init__(self, dimension: int = 384):
        self.dimension = dimension

    def create_index(self) -> faiss.IndexFlatIP:
        return faiss.IndexFlatIP(self.dimension)

    def add_vectors(self, index: faiss.IndexFlatIP, vectors: np.ndarray, metadata: list[dict]):
        if len(vectors.shape) == 1:
            vectors = np.expand_dims(vectors, axis=0)
        index.add(vectors.astype(np.float32))
        # Metadata is managed externally, this signature implies we might just update it

    def search(self, index: faiss.IndexFlatIP, query: np.ndarray, metadata: list[dict], k: int = 3) -> list[dict]:
        if index.ntotal == 0:
            return []
        if len(query.shape) == 1:
            query = np.expand_dims(query, axis=0)
        k = min(k, index.ntotal)
        scores, indices = index.search(query.astype(np.float32), k)
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(metadata):
                res = metadata[idx].copy()
                res['score'] = float(scores[0][i])
                results.append(res)
        return results

    def serialize_index(self, index: faiss.IndexFlatIP, metadata: list[dict] = None) -> bytes:
        chunk = faiss.serialize_index(index)
        data = {'index': chunk, 'metadata': metadata or []}
        return pickle.dumps(data)

    def deserialize_index(self, data: bytes) -> tuple[faiss.IndexFlatIP, list[dict]]:
        if not data:
            return self.create_index(), []
        try:
            parsed = pickle.loads(data)
            index = faiss.deserialize_index(parsed['index'])
            return index, parsed['metadata']
        except Exception:
            return self.create_index(), []
