import re
from typing import List

def clean_text(text: str) -> str:
    """
    Cleans the input text by removing extra whitespace, citations, and other artifacts.
    """
    # Remove citations like [1], [2], etc.
    text = re.sub(r'\[\d+\]', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def chunk_text(text: str, max_tokens: int = 500) -> List[str]:
    """
    Chunks the text into smaller segments based on token count approximation.
    Simple approximation: 1 token ~= 4 characters.
    """
    # Simple character-based chunking as a proxy for token-based chunking
    # This avoids the heavy dependency of a tokenizer for just chunking
    # but we can improve this if needed.
    
    avg_char_per_token = 4
    chunk_size = max_tokens * avg_char_per_token
    
    chunks = []
    current_chunk = ""
    
    # Split by sentences to avoid breaking in the middle of a sentence
    sentences = re.split(r'(?<=[.!?]) +', text)
    
    for sentence in sentences:
        if len(current_chunk) + len(sentence) < chunk_size:
            current_chunk += sentence + " "
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence + " "
            
    if current_chunk:
        chunks.append(current_chunk.strip())
        
    return chunks
