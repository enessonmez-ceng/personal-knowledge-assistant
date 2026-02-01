# Document processing module - Handles file uploads, chunking, and vector storage
from langchain_text_splitters import RecursiveCharacterTextSplitter
import tempfile
import os
from dotenv import load_dotenv
from logger import (Colors, log_error, log_header, log_info, log_success, log_warning)
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
import warnings

# Suppress PyPDF page label warnings
warnings.filterwarnings("ignore", message="Could not reliably determine page label")

load_dotenv()

# Initialize OpenAI embeddings
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    chunk_size=60,
    retry_min_seconds=10
)

# Set up Chroma vector store with persistent storage
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "chroma_db")
chroma = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)


def process_uploaded_file(file_bytes: bytes, filename: str) -> list:
    """
    Process an uploaded file from Streamlit.
    
    Args:
        file_bytes: Binary content of the file (uploaded_file.getvalue())
        filename: Name of the file (uploaded_file.name)
    
    Returns:
        List of chunked documents
    """
    
    # Save to temporary file (LangChain loaders require file paths)
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    
    try:
        # Load PDF files
        if filename.lower().endswith('.pdf'):
            from langchain_community.document_loaders import PyPDFLoader
            loader = PyPDFLoader(tmp_path)
            documents = loader.load()
        
        # Load TXT files
        elif filename.lower().endswith('.txt'):
            from langchain_community.document_loaders import TextLoader
            loader = TextLoader(tmp_path, encoding='utf-8')
            documents = loader.load()
        
        # Load DOCX files
        elif filename.lower().endswith('.docx'):
            from langchain_community.document_loaders import Docx2txtLoader
            loader = Docx2txtLoader(tmp_path)
            documents = loader.load()
        
        else:
            raise ValueError(f"Unsupported file type: {filename}")
        
        # Split documents into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(documents)
        
        # Add source file metadata to each chunk
        for chunk in chunks:
            chunk.metadata["source_file"] = filename
        
        log_success(f"{filename} processed: {len(chunks)} chunks created")
        return chunks
    
    except Exception as e:
        log_error(f"File processing error: {e}")
        raise
    
    finally:
        # Clean up temporary file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def add_to_vectorstore(chunks: list) -> None:
    """Add document chunks to the Chroma vector store."""
    if not chunks:
        log_warning("No chunks to add!")
        return
    
    chroma.add_documents(chunks)
    log_success(f"{len(chunks)} chunks added to Chroma")