from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict
import os
import json
import glob
import logging
from contextlib import asynccontextmanager

from src.scraper.scrape_wiki import scrape_city, save_processed_data
from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore
from src.rag.retriever import Retriever
from src.llm.generator import LLMGenerator

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global variables for RAG components
embedder = None
vector_store = None
retriever = None
llm_generator = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load resources on startup
    global embedder, vector_store, retriever, llm_generator
    
    logger.info("Initializing RAG components...")
    try:
        embedder = Embedder()
        vector_store = VectorStore()
        vector_store.load() # Load existing index if available
        retriever = Retriever(embedder, vector_store)
        llm_generator = LLMGenerator()
        logger.info("RAG components initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize RAG components: {e}")
    
    yield
    
    # Clean up resources on shutdown
    logger.info("Shutting down...")

app = FastAPI(title="Travel LLM Chatbot API", lifespan=lifespan)

# Pydantic Models
class ScrapeRequest(BaseModel):
    cities: List[str]

class ScrapeResponse(BaseModel):
    message: str
    results: List[Dict]

class BuildIndexResponse(BaseModel):
    message: str
    documents_indexed: int

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict]

# Endpoints

@app.post("/scrape", response_model=ScrapeResponse)
async def scrape_cities_endpoint(request: ScrapeRequest, background_tasks: BackgroundTasks):
    """
    Scrapes Wikipedia for the given list of cities.
    """
    results = []
    for city in request.cities:
        data = scrape_city(city)
        if data:
            save_processed_data(data, output_dir="data/processed")
            results.append({"city": city, "status": "success", "chunks": len(data['chunks'])})
        else:
            results.append({"city": city, "status": "failed"})
    
    return {"message": "Scraping completed", "results": results}

@app.post("/build_index", response_model=BuildIndexResponse)
async def build_index_endpoint():
    """
    Builds the FAISS index from processed data.
    """
    global vector_store, embedder
    
    processed_files = glob.glob("data/processed/*.json")
    if not processed_files:
        raise HTTPException(status_code=404, detail="No processed data found. Please scrape cities first.")
    
    all_documents = []
    all_texts = []
    
    for filepath in processed_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            city = data['city']
            url = data['url']
            chunks = data['chunks']
            
            for chunk in chunks:
                all_texts.append(chunk)
                all_documents.append({
                    "text": chunk,
                    "city": city,
                    "url": url
                })
    
    if not all_texts:
        raise HTTPException(status_code=400, detail="No text chunks found in processed data.")
        
    logger.info(f"Generating embeddings for {len(all_texts)} chunks...")
    embeddings = embedder.embed(all_texts)
    
    logger.info("Creating and populating index...")
    vector_store.create_index(embeddings.shape[1])
    vector_store.add_documents(embeddings, all_documents)
    vector_store.save()
    
    return {"message": "Index built successfully", "documents_indexed": len(all_documents)}

@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """
    Answers a user query using RAG.
    """
    global retriever, llm_generator
    
    if not retriever or not llm_generator:
        raise HTTPException(status_code=503, detail="RAG components not initialized.")
        
    # Retrieve relevant documents
    context_docs = retriever.retrieve(request.query)
    
    # Generate answer
    answer = llm_generator.generate_response(request.query, context_docs)
    
    return {"answer": answer, "sources": context_docs}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
