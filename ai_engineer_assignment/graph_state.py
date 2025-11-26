from typing import TypedDict, Optional, List, Dict


class GraphState(TypedDict):
    query: str
    query_type: Optional[str]
    weather_data: Optional[Dict]
    retrieved_documents: Optional[List[Dict]]
    llm_response: Optional[str]
    error: Optional[str]
