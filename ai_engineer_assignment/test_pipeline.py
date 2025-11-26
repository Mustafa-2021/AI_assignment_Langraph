import pytest
from unittest.mock import Mock, patch, MagicMock
from pipeline import AIPipeline
from graph_state import GraphState


class TestAIPipeline:
    @patch('pipeline.VectorStore')
    @patch('pipeline.WeatherAPI')
    @patch('pipeline.ChatOpenAI')
    def setup_method(self, mock_llm, mock_weather, mock_vector):
        self.pipeline = AIPipeline()

    def test_route_query_weather(self):
        state = GraphState(
            query="What's the weather in Paris?",
            query_type=None,
            weather_data=None,
            retrieved_documents=None,
            llm_response=None,
            error=None
        )

        result = self.pipeline.route_query(state)

        assert result["query_type"] == "weather"

    def test_route_query_document(self):
        state = GraphState(
            query="What does the document say about machine learning?",
            query_type=None,
            weather_data=None,
            retrieved_documents=None,
            llm_response=None,
            error=None
        )

        result = self.pipeline.route_query(state)

        assert result["query_type"] == "document"

    def test_decide_next_node_weather(self):
        state = GraphState(
            query="test",
            query_type="weather",
            weather_data=None,
            retrieved_documents=None,
            llm_response=None,
            error=None
        )

        next_node = self.pipeline.decide_next_node(state)

        assert next_node == "weather"

    def test_decide_next_node_document(self):
        state = GraphState(
            query="test",
            query_type="document",
            weather_data=None,
            retrieved_documents=None,
            llm_response=None,
            error=None
        )

        next_node = self.pipeline.decide_next_node(state)

        assert next_node == "document"

    def test_extract_city_from_query(self):
        queries = [
            ("What's the weather in London?", "london"),
            ("Temperature in New York", "new york"),
            ("Weather at Tokyo", "tokyo"),
        ]

        for query, expected_city in queries:
            city = self.pipeline._extract_city_from_query(query)
            assert expected_city in city.lower()

    @patch.object(AIPipeline, 'weather_api')
    def test_fetch_weather(self, mock_weather_api):
        mock_weather_api.get_weather.return_value = {
            "city": "London",
            "country": "GB",
            "temperature": 15.0,
            "status": "success"
        }

        state = GraphState(
            query="Weather in London",
            query_type="weather",
            weather_data=None,
            retrieved_documents=None,
            llm_response=None,
            error=None
        )

        result = self.pipeline.fetch_weather(state)

        assert result["weather_data"] is not None
        assert result["weather_data"]["status"] == "success"

    @patch.object(AIPipeline, 'vector_store')
    def test_retrieve_documents(self, mock_vector_store):
        mock_vector_store.search_similar.return_value = [
            {"text": "Document 1", "score": 0.95, "id": "1"},
            {"text": "Document 2", "score": 0.85, "id": "2"}
        ]

        state = GraphState(
            query="test query",
            query_type="document",
            weather_data=None,
            retrieved_documents=None,
            llm_response=None,
            error=None
        )

        result = self.pipeline.retrieve_documents(state)

        assert result["retrieved_documents"] is not None
        assert len(result["retrieved_documents"]) == 2
