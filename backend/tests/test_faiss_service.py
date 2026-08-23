import pytest
import numpy as np
from app.services.faiss_service import FAISSService

@pytest.fixture
def faiss_service():
    return FAISSService(dimension=4)

def test_create_index(faiss_service):
    idx = faiss_service.create_index()
    assert idx.d == 4
    assert idx.ntotal == 0

def test_add_vectors_and_search(faiss_service):
    idx = faiss_service.create_index()
    vecs = np.array([[1,0,0,0], [0,1,0,0]], dtype=np.float32)
    meta = [{"id": 1}, {"id": 2}]
    
    faiss_service.add_vectors(idx, vecs, meta)
    assert idx.ntotal == 2
    
    query = np.array([1,0,0,0], dtype=np.float32)
    results = faiss_service.search(idx, query, meta, k=1)
    
    assert len(results) == 1
    assert results[0]["id"] == 1
    assert "score" in results[0]

def test_search_k_greater_than_n(faiss_service):
    idx = faiss_service.create_index()
    vecs = np.array([[1,0,0,0]], dtype=np.float32)
    meta = [{"id": 1}]
    faiss_service.add_vectors(idx, vecs, meta)
    
    query = np.array([1,0,0,0], dtype=np.float32)
    results = faiss_service.search(idx, query, meta, k=5)
    assert len(results) == 1

def test_serialize_deserialize(faiss_service):
    idx = faiss_service.create_index()
    vecs = np.array([[1,0,0,0]], dtype=np.float32)
    meta = [{"id": 1}]
    faiss_service.add_vectors(idx, vecs, meta)
    
    data = faiss_service.serialize_index(idx, meta)
    
    new_idx, new_meta = faiss_service.deserialize_index(data)
    assert new_idx.ntotal == 1
    assert new_meta == meta
