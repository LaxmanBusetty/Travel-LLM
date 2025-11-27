import faiss
import numpy as np
import json
import os
import logging
from typing import List, Dict, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self, index_path: str = "embeddings/faiss_index.bin", metadata_path: str = "embeddings/metadata.json"):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.index = None
        self.metadata = []

    def create_index(self, dimension: int):
        """
        Creates a new FAISS index.
        """
        # Using IndexFlatIP (Inner Product) for cosine similarity on normalized vectors
        # Or IndexFlatL2 for Euclidean distance
        # all-mpnet-base-v2 produces normalized vectors, so IP is good for cosine similarity
        self.index = faiss.IndexFlatIP(dimension)
        self.metadata = []
        logger.info(f"Created new FAISS index with dimension {dimension}")

    def add_documents(self, embeddings: np.ndarray, documents: List[Dict]):
        """
        Adds embeddings and corresponding metadata to the index.
        """
        if self.index is None:
            self.create_index(embeddings.shape[1])
        
        if embeddings.shape[1] != self.index.d:
            raise ValueError(f"Embedding dimension {embeddings.shape[1]} does not match index dimension {self.index.d}")

        self.index.add(embeddings)
        self.metadata.extend(documents)
        logger.info(f"Added {len(documents)} documents to index")

    def save(self):
        """
        Saves the FAISS index and metadata to disk.
        """
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        
        with open(self.metadata_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
            
        logger.info(f"Saved index to {self.index_path} and metadata to {self.metadata_path}")

    def load(self):
        """
        Loads the FAISS index and metadata from disk.
        """
        if not os.path.exists(self.index_path) or not os.path.exists(self.metadata_path):
            logger.warning("Index or metadata file not found. Starting with empty index.")
            return

        self.index = faiss.read_index(self.index_path)
        
        with open(self.metadata_path, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)
            
        logger.info(f"Loaded index with {self.index.ntotal} vectors")

    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict]:
        """
        Searches the index for the k nearest neighbors.
        Returns a list of metadata dictionaries with scores.
        """
        if self.index is None or self.index.ntotal == 0:
            logger.warning("Index is empty.")
            return []

        # faiss.search expects a 2D array (n_queries, dimension)
        if len(query_embedding.shape) == 1:
            query_embedding = query_embedding.reshape(1, -1)

        distances, indices = self.index.search(query_embedding, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.metadata):
                item = self.metadata[idx].copy()
                item['score'] = float(distances[0][i])
                results.append(item)
                
        return results
