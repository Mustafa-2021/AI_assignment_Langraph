from typing import Dict, List
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
try:
    from langchain_openai import OpenAIEmbeddings
except ImportError:
    from langchain.embeddings import OpenAIEmbeddings
import config
import uuid


class VectorStore:
    def __init__(self):
        self.client = QdrantClient(host=config.QDRANT_HOST, port=config.QDRANT_PORT)
        self.embeddings = OpenAIEmbeddings(
            model=config.EMBEDDING_MODEL,
            openai_api_key=config.OPENAI_API_KEY
        )
        self.collection_name = config.COLLECTION_NAME
        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        collections = self.client.get_collections().collections
        collection_names = [collection.name for collection in collections]

        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
            )

    def add_documents(self, texts: List[str]) -> List[str]:
        embeddings = self.embeddings.embed_documents(texts)

        points = []
        ids = []

        for i, (text, embedding) in enumerate(zip(texts, embeddings)):
            doc_id = str(uuid.uuid4())
            ids.append(doc_id)

            point = PointStruct(
                id=doc_id,
                vector=embedding,
                payload={"text": text}
            )
            points.append(point)

        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

        return ids

    def search_similar(self, query: str, top_k: int = 3) -> List[Dict]:
        query_embedding = self.embeddings.embed_query(query)

        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=top_k
        )

        documents = []
        for result in results:
            documents.append({
                "text": result.payload["text"],
                "score": result.score,
                "id": result.id
            })

        return documents

    def clear_collection(self):
        try:
            self.client.delete_collection(collection_name=self.collection_name)
        except:
            pass
        self._ensure_collection_exists()
