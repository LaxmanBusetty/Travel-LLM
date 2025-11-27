from typing import List, Dict
from .embedder import Embedder
from .vector_store import VectorStore
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Retriever:
    def __init__(self, embedder: Embedder, vector_store: VectorStore):
        self.embedder = embedder
        self.vector_store = vector_store

    def retrieve(self, query: str, k: int = 5) -> List[Dict]:
        """
        Retrieves top k relevant documents for a given query string.
        """
        logger.info(f"Retrieving top {k} documents for query: {query}")
        
        # Generate embedding for the query
        query_embedding = self.embedder.embed(query)
        
        # Search the vector store
        results = self.vector_store.search(query_embedding, k=k)
        
        return results
