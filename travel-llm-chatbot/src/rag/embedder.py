from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Embedder:
    def __init__(self, model_name: str = 'sentence-transformers/all-mpnet-base-v2'):
        """
        Initializes the Embedder with a specific SentenceTransformer model.
        """
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)

    def embed(self, texts: Union[str, List[str]]) -> np.ndarray:
        """
        Generates embeddings for a single string or a list of strings.
        Returns a numpy array of embeddings.
        """
        if isinstance(texts, str):
            texts = [texts]
            
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return embeddings
