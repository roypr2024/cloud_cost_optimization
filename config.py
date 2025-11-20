"""
Centralized configuration for LLM, Embeddings, and Logging.
Change settings here and they automatically reflect everywhere.
"""

import os
import logging
from pathlib import Path

# ======================== PROJECT PATHS ========================
PROJECT_ROOT = Path(__file__).parent
LOG_DIR = PROJECT_ROOT / "logs"
DATA_DIR = PROJECT_ROOT / "data"
VECTOR_STORE_DIR = PROJECT_ROOT / "faiss_index"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Create directories if they don't exist
LOG_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# ======================== LLM CONFIGURATION ========================
LLM_PROVIDER = "ollama"  
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")
LLM_TEMPERATURE = 0.1

# ======================== EMBEDDINGS CONFIGURATION ========================
EMBEDDING_PROVIDER = "ollama" 
EMBEDDING_MODEL = "nomic-embed-text:latest"

# ======================== VECTOR STORE CONFIGURATION ========================
VECTOR_STORE_TYPE = "faiss"
RETRIEVER_K = 8  

# ======================== LOGGING CONFIGURATION ========================
LOG_FILE = LOG_DIR / "loginfo.log"
LOG_LEVEL = logging.INFO

# Create logger
def get_logger(name: str) -> logging.Logger:
    """Get a configured logger for the given module name."""
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(LOG_LEVEL)
        
        # File handler
        file_handler = logging.FileHandler(LOG_FILE, mode='a', encoding='utf-8')
        file_handler.setLevel(LOG_LEVEL)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        logger.setLevel(LOG_LEVEL)
    
    return logger

# ======================== INITIALIZE OPENAI API KEY ========================
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "sk-dummy-key-for-local-development")
