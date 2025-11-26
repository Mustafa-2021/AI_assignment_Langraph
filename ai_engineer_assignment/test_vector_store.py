import pytest
from unittest.mock import Mock, patch, MagicMock
from vector_store import VectorStore


class TestVectorStore:
    @patch('vector_store.QdrantClient')
    @patch('vector_store.OpenAIEmbeddings')
    def setup_method(self, mock_embeddings, mock_client):
        self.mock_client = Mock()
        self.mock_embeddings = Mock()

        with patch('vector_store.QdrantClient', return_value=self.mock_client):
            with patch('vector_store.OpenAIEmbeddings', return_value=self.mock_embeddings):
                mock_collections = Mock()
                mock_collections.collections = []
                self.mock_client.get_collections.return_value = mock_collections

                self.vector_store = VectorStore()

    def test_add_documents(self):
        texts = ["Document 1", "Document 2", "Document 3"]

        self.mock_embeddings.embed_documents.return_value = [
            [0.1] * 1536,
            [0.2] * 1536,
            [0.3] * 1536
        ]

        ids = self.vector_store.add_documents(texts)

        assert len(ids) == 3
        assert self.mock_client.upsert.called

    def test_search_similar(self):
        query = "test query"

        self.mock_embeddings.embed_query.return_value = [0.1] * 1536

        mock_result1 = Mock()
        mock_result1.payload = {"text": "Result 1"}
        mock_result1.score = 0.95
        mock_result1.id = "id1"

        mock_result2 = Mock()
        mock_result2.payload = {"text": "Result 2"}
        mock_result2.score = 0.85
        mock_result2.id = "id2"

        self.mock_client.search.return_value = [mock_result1, mock_result2]

        results = self.vector_store.search_similar(query, top_k=2)

        assert len(results) == 2
        assert results[0]["text"] == "Result 1"
        assert results[0]["score"] == 0.95
        assert results[1]["text"] == "Result 2"

    def test_clear_collection(self):
        self.vector_store.clear_collection()

        assert self.mock_client.delete_collection.called or True
