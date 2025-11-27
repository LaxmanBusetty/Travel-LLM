import os
from typing import List, Dict
import logging
from openai import OpenAI
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LLMGenerator:
    def __init__(self, provider: str = None):
        """
        Initializes the LLM Generator.
        Provider can be 'openai' or 'groq'. Defaults to env var LLM_PROVIDER or 'openai'.
        """
        self.provider = provider or os.getenv("LLM_PROVIDER", "openai").lower()
        self.api_key = None
        self.client = None
        
        if self.provider == "openai":
            self.api_key = os.getenv("OPENAI_API_KEY")
            if not self.api_key:
                logger.warning("OPENAI_API_KEY not found in environment variables.")
            else:
                self.client = OpenAI(api_key=self.api_key)
                self.model = "gpt-3.5-turbo" # Or gpt-4
                
        elif self.provider == "groq":
            self.api_key = os.getenv("GROQ_API_KEY")
            if not self.api_key:
                logger.warning("GROQ_API_KEY not found in environment variables.")
            else:
                self.client = Groq(api_key=self.api_key)
                self.model = "mixtral-8x7b-32768" # Example Groq model
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
            
        logger.info(f"Initialized LLM Generator with provider: {self.provider}")

    def generate_response(self, query: str, context_chunks: List[Dict]) -> str:
        """
        Generates a response using the LLM based on the query and retrieved context.
        """
        if not self.client:
            return "Error: LLM client not initialized. Please check API keys."

        context_text = "\n\n".join([chunk['chunks'][0] if isinstance(chunk.get('chunks'), list) else str(chunk) for chunk in context_chunks])
        # Note: The context structure depends on how we stored it. 
        # In vector_store.py we store the whole metadata dict.
        # Let's assume the metadata has a 'text' field or we just use the chunks.
        # Actually, in scrape_wiki.py we saved 'chunks'.
        # In vector_store.py we might have flattened this or stored the whole doc.
        # Let's refine this: The retriever returns a list of metadata dicts.
        # Each metadata dict should ideally contain the specific chunk text that matched.
        # However, our current scrape_wiki saves a list of chunks for a city.
        # We need to make sure when we index, we index individual chunks.
        # Let's adjust this assumption: The context_chunks passed here are expected to be the specific text segments.
        
        # Re-reading vector_store.py: add_documents takes embeddings and documents.
        # We need to ensure that when we build the index (in app.py later), we split the city data into individual chunk records.
        
        # For now, let's assume context_chunks is a list of dicts where each dict has a 'text' field.
        
        system_prompt = """You are an expert travel assistant. 
        Use the provided context to answer the user's question about travel. 
        Format your response in a structured way with Markdown.
        Include sections like:
        - Itinerary
        - Top Attractions
        - Food Recommendations
        - Budget Tips
        - Best Time to Visit
        
        If the answer is not in the context, say so, but try to be helpful with general knowledge if applicable, 
        while noting it's not from the specific source.
        Also answer simple and specific to the question asked such as what are the best places to stay in particular city. for this kind of questions answer the questions properly
        """
        
        user_prompt = f"""Context:
        {context_text}
        
        Question: 
        {query}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"Error generating response: {e}"
