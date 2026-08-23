import pytest
import numpy as np
from unittest.mock import patch, MagicMock
from app.services.embedding_service import EmbeddingService

@pytest.fixture
def embedding_service():
    with patch("app.services.embedding_service.SentenceTransformer") as mock_st:
        mock_model = MagicMock()
        mock_model.encode.return_value = np.ones((384,), dtype=np.float32)
        mock_st.return_value = mock_model
        
        service = EmbeddingService("test-model")
        service.load_model()
        return service

def test_encode(embedding_service):
    vec = embedding_service.encode("test text")
    assert vec.shape == (384,)
    # Check normalization
    assert np.isclose(np.linalg.norm(vec), 1.0)

def test_encode_batch(embedding_service):
    embedding_service._model.encode.return_value = np.ones((2, 384), dtype=np.float32)
    vecs = embedding_service.encode_batch(["test 1", "test 2"])
    assert vecs.shape == (2, 384)
    assert np.isclose(np.linalg.norm(vecs[0]), 1.0)

def test_is_loaded(embedding_service):
    assert embedding_service.is_loaded() is True
    
    empty_service = EmbeddingService("test")
    assert empty_service.is_loaded() is False
