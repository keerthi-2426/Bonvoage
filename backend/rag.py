import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

from dotenv import load_dotenv

load_dotenv()


# --------------------------------------------------
# Paths
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_DIR = os.path.join(
    BASE_DIR,
    "uploads"
)

VECTOR_DIR = os.path.join(
    BASE_DIR,
    "data",
    "faiss_index"
)


# --------------------------------------------------
# Create directories
# --------------------------------------------------

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)

os.makedirs(
    os.path.dirname(VECTOR_DIR),
    exist_ok=True
)


# --------------------------------------------------
# Embeddings
# --------------------------------------------------

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)


# --------------------------------------------------
# Load PDF
# --------------------------------------------------

def load_pdf(file_path: str):

    loader = PyPDFLoader(file_path)

    documents = loader.load()

    return documents


# --------------------------------------------------
# Split documents
# --------------------------------------------------

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(
        documents
    )

    return chunks


# --------------------------------------------------
# Create vector store
# --------------------------------------------------

def create_vector_store(chunks):

    vector_store = FAISS.from_documents(
        chunks,
        embeddings
    )

    vector_store.save_local(
        VECTOR_DIR
    )

    return vector_store


# --------------------------------------------------
# Process PDF
# --------------------------------------------------

def process_pdf(file_path: str):

    documents = load_pdf(
        file_path
    )

    chunks = split_documents(
        documents
    )

    vector_store = create_vector_store(
        chunks
    )

    return {
        "pages": len(documents),
        "chunks": len(chunks),
        "vector_store": vector_store
    }


# --------------------------------------------------
# Load existing vector store
# --------------------------------------------------

def load_vector_store():

    if not os.path.exists(
        os.path.join(
            VECTOR_DIR,
            "index.faiss"
        )
    ):
        return None

    vector_store = FAISS.load_local(
        VECTOR_DIR,
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


# --------------------------------------------------
# Retrieve relevant document information
# --------------------------------------------------

def retrieve_context(
    question: str,
    k: int = 4
):

    vector_store = load_vector_store()

    if vector_store is None:
        return ""

    documents = vector_store.similarity_search(
        question,
        k=k
    )

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    return context