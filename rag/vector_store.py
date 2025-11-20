from langchain_community.document_loaders import CSVLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
import json
import os
from config import get_logger, EMBEDDING_MODEL, VECTOR_STORE_DIR, DATA_DIR

logger = get_logger(__name__)

def build_vector_store():
    """Build vector store from CSV, Markdown, and JSON pricing data."""
    try:
        logger.info("Starting vector store build...")
        embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
        logger.info(f"Initialized embeddings with model: {EMBEDDING_MODEL}")

        # CSV
        csv_path = DATA_DIR / "cloud_usage_report_clean.csv"
        logger.info(f"Loading CSV from: {csv_path}")
        csv_docs = CSVLoader(str(csv_path)).load()
        logger.info(f"Loaded {len(csv_docs)} documents from CSV")

        # Markdown
        md_path = DATA_DIR / "optimization_guidelines.md"
        logger.info(f"Loading Markdown from: {md_path}")
        md_docs = UnstructuredMarkdownLoader(str(md_path)).load()
        logger.info(f"Loaded {len(md_docs)} documents from Markdown")

        # JSON Pricing
        json_path = DATA_DIR / "cloud_pricing_reference.json"
        logger.info(f"Loading JSON pricing from: {json_path}")
        with open(json_path) as f:
            pricing = json.load(f)
        pricing_docs = []
        for provider in ["aws", "azure"]:
            for service in pricing[provider]:
                content = json.dumps(pricing[provider][service])
                pricing_docs.append(Document(page_content=content, metadata={"provider": provider, "service": service}))
        pricing_docs.append(Document(page_content=json.dumps(pricing["alternatives"]), metadata={"source": "alternatives"}))
        logger.info(f"Created {len(pricing_docs)} documents from JSON pricing")

        # Split & Build
        logger.info("Splitting documents with recursive text splitter...")
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
        all_docs = csv_docs + md_docs + pricing_docs
        chunks = splitter.split_documents(all_docs)
        logger.info(f"Created {len(chunks)} chunks from {len(all_docs)} documents")

        logger.info("Building FAISS vector store...")
        vectorstore = FAISS.from_documents(chunks, embeddings)
        vectorstore.save_local(str(VECTOR_STORE_DIR))
        logger.info(f"Successfully built and saved vector store with {len(chunks)} chunks to {VECTOR_STORE_DIR}")
        return vectorstore
    except Exception as e:
        logger.error(f"Error building vector store: {str(e)}", exc_info=True)
        raise

def load_vectorstore():
    """Load existing vector store from disk."""
    try:
        logger.info(f"Loading vector store from: {VECTOR_STORE_DIR}")
        embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = FAISS.load_local(str(VECTOR_STORE_DIR), embeddings, allow_dangerous_deserialization=True)
        logger.info("Successfully loaded vector store")
        return vectorstore
    except Exception as e:
        logger.error(f"Error loading vector store: {str(e)}", exc_info=True)
        raise