# Cloud Cost Optimization Advisor - Restructured

## New Project Structure with Logging and Centralized Configuration

### 📋 Overview of Changes

Your application has been restructured with comprehensive logging and centralized configuration management. All changes are saved and reflected in `logs/loginfo.log`.

### 🔧 Configuration (NEW)

**File: `config.py`**
- **Single source of truth** for all LLM and embeddings settings
- Change model configurations in one place, automatically reflects everywhere

#### Key Configuration Options:

```python
# LLM Settings
LLM_PROVIDER = "ollama"
LLM_MODEL = "llama3.2:3b"        # Change to: "llama3.1:8b", "mistral", etc.
LLM_TEMPERATURE = 0.1

# Embeddings Settings
EMBEDDING_PROVIDER = "ollama"
EMBEDDING_MODEL = "nomic-embed-text:latest"

# Vector Store Settings
VECTOR_STORE_TYPE = "faiss"
RETRIEVER_K = 8                  # Default documents to retrieve

# Logging
LOG_FILE = "logs/loginfo.log"
LOG_LEVEL = logging.INFO
```

### 📝 Logging Features

Every action is now logged with timestamps. View logs in `logs/loginfo.log`:

**What's Logged:**
- ✅ Application startup/shutdown
- ✅ Dependency loading
- ✅ Vector store operations (build, load, retrieve)
- ✅ LLM/Agent initialization
- ✅ User queries and responses
- ✅ Errors with full stack traces
- ✅ Reranking operations
- ✅ CrewAI task execution
- ✅ Report generation

**Log Format:**
```
2024-11-19 14:30:45 - app - INFO - Application started
2024-11-19 14:30:46 - config - INFO - Initialized ChatOllama with model: llama3.2:3b
2024-11-19 14:31:02 - rag.vector_store - INFO - Retrieved 3 documents
```

### 📁 Modified Files

#### 1. **config.py** (NEW)
- Centralized configuration for LLM, embeddings, and logging
- Project paths (logs, data, reports, vector store)
- Logger factory function

#### 2. **app.py** (Updated)
- Added comprehensive logging for all operations
- Error handling with logging
- Cleaner exception messages
- Tab-by-tab logging for user activities

#### 3. **agents/crew_system.py** (Updated)
- Imports settings from `config.py`
- Tool execution logging
- Agent/Task initialization logging
- Report generation logging
- Error tracking with stack traces

#### 4. **rag/vector_store.py** (Updated)
- Logging for build process (chunks created, documents loaded)
- Document loading from CSV, Markdown, JSON logging
- Vector store save/load operations tracked
- Error handling with context

#### 5. **rag/reranker.py** (Updated)
- Reranking operation logging
- Document score tracking
- JSON parsing error logging

### 🚀 Quick Start

1. **View Logs:**
   ```bash
   # Real-time
   tail -f logs/loginfo.log
   
   # Windows PowerShell
   Get-Content logs/loginfo.log -Wait
   ```

2. **Change LLM Model:**
   ```python
   # In config.py - Line 16
   LLM_MODEL = "llama3.1:8b"  # Changed from "llama3.2:3b"
   # Automatically used everywhere!
   ```

3. **Change Retriever Size:**
   ```python
   # In config.py - Line 24
   RETRIEVER_K = 10  # Changed from 8
   # Automatically used in all retrievals!
   ```

### 🔍 Example Log Output

```
2024-11-19 14:30:45 - app - INFO - ================================================================================
2024-11-19 14:30:45 - app - INFO - Application started
2024-11-19 14:30:45 - app - INFO - LLM Model: llama3.2:3b
2024-11-19 14:30:46 - config - INFO - Initialized ChatOllama with model: llama3.2:3b
2024-11-19 14:30:46 - rag.vector_store - INFO - Loading vector store from: C:\Users\probi\Python_Example_Project\GenAIE2\faiss_index
2024-11-19 14:30:47 - rag.vector_store - INFO - Successfully loaded vector store
2024-11-19 14:30:48 - app - INFO - Streamlit page configured
2024-11-19 14:31:02 - app - INFO - User accessed Pure RAG tab
2024-11-19 14:31:15 - app - INFO - Running Pure RAG with query: How to reduce S3 costs?
2024-11-19 14:31:15 - rag.vector_store - INFO - Retrieved 3 documents
2024-11-19 14:31:16 - app - INFO - Pure RAG query completed successfully
```

### 📊 Directory Structure

```
GenAIE2/
├── config.py                          # ← NEW: Centralized configuration
├── app.py                             # ← Updated with logging
├── logs/
│   └── loginfo.log                    # ← Auto-generated: All logs here
├── agents/
│   └── crew_system.py                 # ← Updated with logging
├── rag/
│   ├── vector_store.py               # ← Updated with logging
│   ├── reranker.py                   # ← Updated with logging
│   └── rag_tools.py
├── prompts/
│   ├── pure_rag.txt
│   ├── rerank.txt
│   ├── react_agent.txt
│   └── crewai_agents.txt
├── data/
│   ├── cloud_pricing_reference.json
│   ├── cloud_usage_report_clean.csv
│   └── optimization_guidelines.md
├── faiss_index/                       # Vector store (auto-created)
└── reports/                           # Generated reports
```

### 🛠️ Benefits of This Structure

✅ **Single Point of Configuration** - Change LLM/embeddings once  
✅ **Complete Audit Trail** - Every action logged with timestamps  
✅ **Error Debugging** - Full stack traces in logs  
✅ **Performance Monitoring** - Track execution times and document counts  
✅ **Production Ready** - Professional logging for deployment  
✅ **Easy Maintenance** - Centralized config reduces bugs  

### 📌 Next Steps

1. **Monitor logs:** `tail -f logs/loginfo.log` during execution
2. **Change models in `config.py`** and restart app
3. **Check logs** for any errors or warnings
4. **Customize log level** in `config.py` if needed (DEBUG, INFO, WARNING, ERROR)
