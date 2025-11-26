from typing import Dict
from langgraph.graph import StateGraph, END
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    from langchain.chat_models import ChatOpenAI
try:
    from langchain_core.prompts import ChatPromptTemplate
except ImportError:
    from langchain.prompts import ChatPromptTemplate
from graph_state import GraphState
from weather_api import WeatherAPI
from vector_store import VectorStore
import config
import re


class AIPipeline:
    def __init__(self):
        self.weather_api = WeatherAPI()
        self.vector_store = VectorStore()
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            openai_api_key=config.OPENAI_API_KEY,
            temperature=0.7
        )
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(GraphState)

        workflow.add_node("router", self.route_query)
        workflow.add_node("fetch_weather", self.fetch_weather)
        workflow.add_node("retrieve_documents", self.retrieve_documents)
        workflow.add_node("generate_response", self.generate_response)

        workflow.set_entry_point("router")
        workflow.add_conditional_edges(
            "router",
            self.decide_next_node,
            {
                "weather": "fetch_weather",
                "document": "retrieve_documents"
            }
        )
        workflow.add_edge("fetch_weather", "generate_response")
        workflow.add_edge("retrieve_documents", "generate_response")
        workflow.add_edge("generate_response", END)

        return workflow.compile()
    
    def route_query(self, state: GraphState) -> GraphState:
        query = state["query"].lower()

        weather_keywords = ["weather", "temperature", "forecast", "climate", "rain", "sunny", "cloudy"]

        is_weather_query = any(keyword in query for keyword in weather_keywords)

        state["query_type"] = "weather" if is_weather_query else "document"
        return state

    def decide_next_node(self, state: GraphState) -> str:
        return state["query_type"]

    def fetch_weather(self, state: GraphState) -> GraphState:
        query = state["query"]

        city = self._extract_city_from_query(query)

        if not city:
            state["error"] = "Could not identify city from query"
            return state

        weather_data = self.weather_api.get_weather(city)
        state["weather_data"] = weather_data

        return state
    
    def _extract_city_from_query(self, query: str) -> str:
        query_lower = query.lower()

        patterns = [
            r"weather (?:in|at|for) ([a-zA-Z\s]+)",
            r"temperature (?:in|at|of) ([a-zA-Z\s]+)",
            r"(?:in|at) ([a-zA-Z\s]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, query_lower)
            if match:
                return match.group(1).strip()

        words = query.split()
        if len(words) > 0:
            return words[-1]

        return "Mumbai"

    def retrieve_documents(self, state: GraphState) -> GraphState:
        query = state["query"]

        documents = self.vector_store.search_similar(query, top_k=3)
        state["retrieved_documents"] = documents

        return state
    
    def generate_response(self, state: GraphState) -> GraphState:
        query = state["query"]
        query_type = state["query_type"]

        if query_type == "weather":
            weather_data = state.get("weather_data", {})

            if weather_data.get("status") == "error":
                state["llm_response"] = weather_data.get("message", "Error fetching weather data")
                return state

            weather_text = self.weather_api.format_weather_response(weather_data)

            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful weather assistant. Provide a natural, conversational response about the weather."),
                ("user", f"Based on this weather data:\n{weather_text}\n\nAnswer this question: {query}")
            ])

        else:
            documents = state.get("retrieved_documents", [])

            if not documents:
                state["llm_response"] = "I couldn't find relevant information in the documents to answer your question."
                return state

            context = "\n\n".join([doc["text"] for doc in documents])

            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful assistant. Answer questions based on the provided context. If the answer is not in the context, say so."),
                ("user", f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:")
            ])

        chain = prompt | self.llm
        response = chain.invoke({})

        state["llm_response"] = response.content
        return state

    def process_query(self, query: str) -> Dict:
        initial_state = GraphState(
            query=query,
            query_type=None,
            weather_data=None,
            retrieved_documents=None,
            llm_response=None,
            error=None
        )

        result = self.graph.invoke(initial_state)
        return result
