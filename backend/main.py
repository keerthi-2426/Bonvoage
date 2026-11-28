import json
import os
import uuid
from datetime import datetime

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException
)

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

from pypdf import PdfReader

from vector_store import (
    split_into_chunks,
    search
)

from knowledge import (
    answer_general_question,
    explore_destination,
    search_destinations
)

from itinerary import generate_itinerary


# =========================================================
# APP
# =========================================================

app = FastAPI(
    title="Bonvoyage Travel Planning Assistant",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# =========================================================
# DIRECTORIES
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

UPLOAD_DIR = os.path.join(
    BASE_DIR,
    "uploads"
)

DB_FILE = os.path.join(
    DATA_DIR,
    "db.json"
)


os.makedirs(
    DATA_DIR,
    exist_ok=True
)

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


# =========================================================
# DATABASE
# =========================================================

DEFAULT_DB = {
    "documents": [],
    "trips": [],
    "chat_history": [],
    "sessions": []
}


def load_db():

    if not os.path.exists(DB_FILE):

        save_db(DEFAULT_DB)

        return DEFAULT_DB.copy()

    try:

        with open(
            DB_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        for key in DEFAULT_DB:

            if key not in data:

                data[key] = []

        return data

    except Exception:

        save_db(DEFAULT_DB)

        return DEFAULT_DB.copy()


def save_db(data):

    with open(
        DB_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )


# =========================================================
# TEXT EXTRACTION
# =========================================================

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md",
    ".csv",
    ".json"
}


def extract_pdf_text(file_path):

    reader = PdfReader(file_path)

    text = []

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:

            text.append(page_text)

    return "\n".join(text)


def extract_text(file_path):

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension == ".pdf":

        return extract_pdf_text(
            file_path
        )

    with open(
        file_path,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as file:

        return file.read()


# =========================================================
# REQUEST MODELS
# =========================================================

class ChatRequest(BaseModel):

    question: str

    session_id: str | None = None

    trip_id: str | None = None


class TripRequest(BaseModel):

    destination: str

    start_date: str

    end_date: str

    travelers: int = 1

    budget: str = ""

    interests: str = ""


# =========================================================
# QUERY ROUTER
# =========================================================

DOCUMENT_KEYWORDS = [
    "my flight",
    "my ticket",
    "my itinerary",
    "my booking",
    "my hotel",
    "my reservation",
    "my train",
    "my visa",
    "my document",
    "uploaded",
    "pdf",
    "layover",
    "booking number",
    "flight number",
    "departure time",
    "arrival time",
    "check-in time",
    "check in time",
    "confirmation number",
    "terminal",
    "gate",
    "baggage"
]


GENERAL_KEYWORDS = [
    "best time",
    "places to visit",
    "things to do",
    "currency",
    "food",
    "weather",
    "visa",
    "budget",
    "packing",
    "hotel",
    "tourist"
]


def classify_question(question):

    text = question.lower()

    document_score = 0

    general_score = 0

    for keyword in DOCUMENT_KEYWORDS:

        if keyword in text:

            document_score += 1

    for keyword in GENERAL_KEYWORDS:

        if keyword in text:

            general_score += 1

    if document_score > 0 and general_score > 0:

        return "HYBRID"

    if document_score > 0:

        return "DOCUMENT"

    return "GENERAL"


# =========================================================
# DOCUMENT SEARCH
# =========================================================

def get_all_chunks(db):

    chunks = []

    for document in db["documents"]:

        for chunk in document.get(
            "chunks",
            []
        ):

            chunks.append(
                {
                    "document_id": document["id"],
                    "filename": document["filename"],
                    "chunk_id": chunk["chunk_id"],
                    "text": chunk["text"]
                }
            )

    return chunks


def search_user_documents(
    question,
    db
):

    chunks = get_all_chunks(db)

    return search(
        question,
        chunks,
        top_k=5
    )


def build_document_answer(
    question,
    results
):

    if not results:

        return (
            "I couldn't find this information "
            "in your uploaded documents."
        )

    best_results = results[:3]

    answer_parts = []

    for result in best_results:

        answer_parts.append(
            result["text"]
        )

    answer = "\n\n".join(
        answer_parts
    )

    return (
        "I found the following information "
        "in your uploaded documents:\n\n"
        + answer
    )


# =========================================================
# HYBRID ANSWER
# =========================================================

def build_hybrid_answer(
    question,
    document_results
):

    document_answer = build_document_answer(
        question,
        document_results
    )

    general_answer = answer_general_question(
        question
    )

    return (
        f"{document_answer}\n\n"
        f"Additional travel guidance:\n"
        f"{general_answer}"
    )


# =========================================================
# CHAT
# =========================================================

@app.post("/api/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    db = load_db()

    query_type = classify_question(
        question
    )

    document_results = []

    if query_type in [
        "DOCUMENT",
        "HYBRID"
    ]:

        document_results = search_user_documents(
            question,
            db
        )

    if query_type == "DOCUMENT":

        answer = build_document_answer(
            question,
            document_results
        )

    elif query_type == "HYBRID":

        answer = build_hybrid_answer(
            question,
            document_results
        )

    else:

        answer = answer_general_question(
            question
        )

    history_item = {
        "id": str(uuid.uuid4()),
        "session_id": request.session_id,
        "trip_id": request.trip_id,
        "question": question,
        "answer": answer,
        "type": query_type,
        "created_at": datetime.now().isoformat()
    }

    db["chat_history"].append(
        history_item
    )

    save_db(db)

    sources = []

    for result in document_results:

        sources.append(
            {
                "filename": result["filename"],
                "chunk_id": result["chunk_id"],
                "score": result["score"]
            }
        )

    return {
        "answer": answer,
        "type": query_type,
        "sources": sources
    }


# =========================================================
# DOCUMENT UPLOAD
# =========================================================

@app.post("/api/documents")
async def upload_document(
    file: UploadFile = File(...)
):

    filename = file.filename or ""

    extension = os.path.splitext(
        filename
    )[1].lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file type. "
                "Use PDF, TXT, MD, CSV or JSON."
            )
        )

    document_id = str(
        uuid.uuid4()
    )

    safe_filename = (
        document_id
        + "_"
        + os.path.basename(filename)
    )

    file_path = os.path.join(
        UPLOAD_DIR,
        safe_filename
    )

    content = await file.read()

    with open(
        file_path,
        "wb"
    ) as output:

        output.write(content)

    try:

        text = extract_text(
            file_path
        )

    except Exception as error:

        os.remove(file_path)

        raise HTTPException(
            status_code=400,
            detail=f"Could not read file: {error}"
        )

    if not text.strip():

        os.remove(file_path)

        raise HTTPException(
            status_code=400,
            detail="The uploaded file contains no readable text."
        )

    chunks = split_into_chunks(
        text
    )

    chunk_data = []

    for index, chunk in enumerate(chunks):

        chunk_data.append(
            {
                "chunk_id": index,
                "text": chunk
            }
        )

    document = {
        "id": document_id,
        "filename": filename,
        "stored_filename": safe_filename,
        "file_path": file_path,
        "file_type": extension,
        "size": len(content),
        "chunks": chunk_data,
        "created_at": datetime.now().isoformat()
    }

    db = load_db()

    db["documents"].append(
        document
    )

    save_db(db)

    return {
        "message": "Document uploaded successfully.",
        "document": {
            "id": document_id,
            "filename": filename,
            "file_type": extension,
            "size": len(content),
            "chunks": len(chunk_data)
        }
    }


# =========================================================
# GET DOCUMENTS
# =========================================================

@app.get("/api/documents")
def get_documents():

    db = load_db()

    documents = []

    for document in db["documents"]:

        documents.append(
            {
                "id": document["id"],
                "filename": document["filename"],
                "file_type": document["file_type"],
                "size": document["size"],
                "chunks": len(
                    document.get(
                        "chunks",
                        []
                    )
                ),
                "created_at": document["created_at"]
            }
        )

    return documents


# =========================================================
# DELETE DOCUMENT
# =========================================================

@app.delete("/api/documents/{document_id}")
def delete_document(
    document_id: str
):

    db = load_db()

    document = next(
        (
            item
            for item in db["documents"]
            if item["id"] == document_id
        ),
        None
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = document.get(
        "file_path"
    )

    if file_path and os.path.exists(
        file_path
    ):

        os.remove(file_path)

    db["documents"] = [
        item
        for item in db["documents"]
        if item["id"] != document_id
    ]

    save_db(db)

    return {
        "message": "Document deleted successfully."
    }


# =========================================================
# TRIP PLAN
# =========================================================

@app.post("/api/trip-plan")
def create_trip_plan(
    request: TripRequest
):

    itinerary = generate_itinerary(
        destination=request.destination,
        start_date=request.start_date,
        end_date=request.end_date,
        travelers=request.travelers,
        budget=request.budget,
        interests=request.interests
    )

    trip_id = str(
        uuid.uuid4()
    )

    trip = {
        "id": trip_id,
        **itinerary,
        "created_at": datetime.now().isoformat()
    }

    db = load_db()

    db["trips"].append(
        trip
    )

    save_db(db)

    return trip


# =========================================================
# GET TRIPS
# =========================================================

@app.get("/api/trips")
def get_trips():

    db = load_db()

    return db["trips"]


# =========================================================
# GET SINGLE TRIP
# =========================================================

@app.get("/api/trips/{trip_id}")
def get_trip(
    trip_id: str
):

    db = load_db()

    trip = next(
        (
            item
            for item in db["trips"]
            if item["id"] == trip_id
        ),
        None
    )

    if not trip:

        raise HTTPException(
            status_code=404,
            detail="Trip not found."
        )

    return trip


# =========================================================
# DELETE TRIP
# =========================================================

@app.delete("/api/trips/{trip_id}")
def delete_trip(
    trip_id: str
):

    db = load_db()

    exists = any(
        item["id"] == trip_id
        for item in db["trips"]
    )

    if not exists:

        raise HTTPException(
            status_code=404,
            detail="Trip not found."
        )

    db["trips"] = [
        item
        for item in db["trips"]
        if item["id"] != trip_id
    ]

    save_db(db)

    return {
        "message": "Trip deleted successfully."
    }


# =========================================================
# EXPLORE
# =========================================================

@app.get("/api/explore")
def explore(
    destination: str = ""
):

    if destination.strip():

        return explore_destination(
            destination
        )

    return {
        "destinations": [
            explore_destination(country)
            for country in [
                "Japan",
                "France",
                "Italy",
                "India",
                "Thailand",
                "Singapore",
                "UAE",
                "Australia",
                "USA"
            ]
        ]
    }


# =========================================================
# CHAT HISTORY
# =========================================================

@app.get("/api/chat/history")
def chat_history():

    db = load_db()

    return db["chat_history"]


# =========================================================
# HEALTH CHECK
# =========================================================

@app.get("/")
def root():

    return {
        "message": "Bonvoyage Travel Planning Assistant is running",
        "status": "success"
    }
