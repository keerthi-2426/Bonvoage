# Bonvoyage

AI-powered Travel Planning Website.

## Features

- Explore destinations
- Plan trips
- Generate itineraries
- Upload travel documents
- PDF text extraction
- TF-IDF document retrieval
- Cosine similarity
- Intelligent query routing
- GENERAL questions
- DOCUMENT questions
- HYBRID questions
- Saved trips
- Chat history

## Tech Stack

### Frontend

- React
- Vite
- React Router
- CSS

### Backend

- Python
- FastAPI
- Pydantic
- PyPDF

### Retrieval

- TF-IDF
- Cosine Similarity
- Pure Python

### Storage

- JSON flat-file database

## Run Backend

```bash
cd backend

pip install -r requirements.txt

uvicorn main:app --reload