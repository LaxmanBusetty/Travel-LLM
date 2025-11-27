import requests
from bs4 import BeautifulSoup
import os
import json
from typing import List, Dict
import logging
from .clean_text import clean_text, chunk_text

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_wikipedia_url(city: str) -> str:
    """
    Constructs the Wikipedia URL for a given city.
    """
    # Basic assumption: City name maps directly to URL path
    # In a real scenario, we might want to search or handle disambiguation
    return f"https://en.wikipedia.org/wiki/{city.replace(' ', '_')}"

def scrape_city(city: str) -> Dict:
    """
    Scrapes Wikipedia content for a given city.
    Extracts relevant sections: Tourism, Geography, Culture, etc.
    """
    url = get_wikipedia_url(city)
    logger.info(f"Scraping {city} from {url}")
    
    headers = {
        "User-Agent": "TravelLLMChatbot/1.0 (https://github.com/yourusername/travel-llm-chatbot; contact@example.com)"
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return None

    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Extract main content
    content = soup.find(id="mw-content-text")
    if not content:
        logger.error("Could not find content on page")
        return None

    # We want to capture text from paragraphs, but also keep track of headers to know sections
    # For simplicity in this version, we will grab all text from paragraphs
    # A more advanced version would parse by section.
    
    text_content = ""
    for paragraph in content.find_all('p'):
        text_content += paragraph.get_text() + "\n"
        
    cleaned_text = clean_text(text_content)
    chunks = chunk_text(cleaned_text)
    
    return {
        "city": city,
        "url": url,
        "chunks": chunks
    }

def save_processed_data(data: Dict, output_dir: str = "data/processed"):
    """
    Saves the processed data to a JSON file.
    """
    if not data:
        return

    os.makedirs(output_dir, exist_ok=True)
    filename = f"{data['city'].replace(' ', '_').lower()}.json"
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    logger.info(f"Saved processed data to {filepath}")

if __name__ == "__main__":
    # Test run
    cities = ["Paris", "Tokyo", "New York City"]
    for city in cities:
        data = scrape_city(city)
        save_processed_data(data, output_dir="travel-llm-chatbot/data/processed")
