# Travel LLM Chatbot

A production-ready Travel Chatbot application using Python, FastAPI, FAISS, and Streamlit. This application scrapes travel data from Wikipedia, indexes it using FAISS, and provides a RAG-based chat interface for users to ask travel-related questions.

## Features

- **Wikipedia Scraper**: Fetches and processes travel data for specified cities.
- **RAG Pipeline**: Uses `sentence-transformers` for embedding and `FAISS` for efficient similarity search.
- **LLM Integration**: Supports OpenAI and Groq for generating responses.
- **FastAPI Backend**: Exposes endpoints for scraping, indexing, and querying.
- **Streamlit UI**: Beautiful, travel-themed chat interface with "Wanderlust AI" branding.
- **Dockerized**: Fully containerized for easy deployment.

## Project Structure

```
travel-llm-chatbot/
├── data/               # Stored data (raw and processed)
├── embeddings/         # FAISS index and metadata
├── src/
│   ├── scraper/        # Scraping logic
│   ├── rag/            # RAG pipeline (Embedder, VectorStore, Retriever)
│   ├── llm/            # LLM generation logic
│   ├── api/            # FastAPI backend
│   └── ui/             # Streamlit frontend
├── Dockerfile          # Docker configuration
├── docker-compose.yml  # Docker Compose configuration
├── requirements.txt    # Python dependencies
├── run_locally.sh      # Helper script for local execution
└── .env.example        # Environment variables template
```

## Prerequisites

- Python 3.11+ (for local run)
- Docker and Docker Compose (optional, for containerized run)
- API Key for OpenAI or Groq.

## Quick Start (Local)

The easiest way to run the application is using the provided helper script, which handles virtual environment creation and dependency installation automatically.

1. **Clone the repository** (if applicable) or navigate to the project directory.

2. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and fill in your API keys.
   ```bash
   cp .env.example .env
   # Edit .env with your keys
   ```

3. **Run the Application**:
   ```bash
   ./run_locally.sh
   ```
   This script will:
   - Create a Python 3.11 virtual environment (`venv`).
   - Install all dependencies.
   - Start the Backend and Frontend services.

4. **Access the App**:
   - Frontend: [http://localhost:8501](http://localhost:8501)

## Docker Setup

1. **Build and Run**:
   ```bash
   docker compose up --build
   ```

2. **Access the Application**:
   - **Frontend (Streamlit)**: [http://localhost:8501](http://localhost:8501)
   - **Backend (FastAPI)**: [http://localhost:8000/docs](http://localhost:8000/docs)

## Usage

1. **Scrape Data**:
   - Go to the "Control Panel" in the sidebar.
   - Enter a list of cities (e.g., "Paris, Tokyo").
   - Click "Scrape Cities".

2. **Build Index**:
   - After scraping, click "Build Knowledge Base".
   - This will generate embeddings and create the FAISS index.

3. **Chat**:
   - Use the chat interface to ask questions like "What are the top attractions in Paris?" or "Give me a 3-day itinerary for Tokyo."

## Development

To run locally manually (without the script):

1. Create and activate a virtual environment (Python 3.11 recommended):
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run Backend (Terminal 1):
   ```bash
   uvicorn src.api.app:app --reload
   ```

4. Run Frontend (Terminal 2):
   ```bash
   streamlit run src/ui/app.py
   ```
