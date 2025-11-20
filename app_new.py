import streamlit as st
import os
from config import get_logger, LLM_MODEL, VECTOR_STORE_DIR

logger = get_logger(__name__)
logger.info("=" * 80)
logger.info("Application started")
logger.info(f"LLM Model: {LLM_MODEL}")
logger.info("Using simplified Ollama agent (no OpenAI required)")

# Auto-build index if missing
if not VECTOR_STORE_DIR.exists():
    logger.warning("FAISS index not found – building now (first time only)...")
    st.warning("FAISS index not found – building now (first time only)...")
    from rag.vector_store import build_vector_store
    with st.spinner("Building vector store (~30-60 sec)..."):
        try:
            build_vector_store()
            logger.info("Vector store built successfully")
            st.success("Index ready!")
        except Exception as e:
            logger.error(f"Failed to build vector store: {str(e)}", exc_info=True)
            st.error(f"Failed to build vector store: {str(e)}")
            st.stop()
else:
    logger.info("FAISS index already exists")

try:
    logger.info("Loading dependencies...")
    from rag.vector_store import build_vector_store, load_vectorstore
    from langchain_ollama import ChatOllama
    from agents.crew_system_simple import run_crew_analysis  # Use simplified version (no OpenAI)
    from rag.reranker import llm_rerank
    from langchain_classic.agents import create_react_agent, AgentExecutor
    from langchain_core.prompts import PromptTemplate
    logger.info("All dependencies loaded successfully")
    
    llm = ChatOllama(model=LLM_MODEL, temperature=0.1)
    logger.info(f"LLM initialized: {LLM_MODEL}")
except Exception as e:
    logger.error(f"Failed to load dependencies: {str(e)}", exc_info=True)
    st.error(f"Failed to load dependencies: {str(e)}")
    st.stop()

st.set_page_config(page_title="Cloud Cost Optimizer", layout="wide")
st.title("☁️ Cloud Cost Optimization Advisor – 4-Stage RAG Evolution")
logger.info("Streamlit page configured")

tab1, tab2, tab3, tab4 = st.tabs(["1. Pure RAG", "2. RAG + Re-Rank", "3. ReAct Agent", "4. Agentic Analysis"])

# Load prompts
try:
    logger.info("Loading prompts...")
    pure_prompt = open("prompts/pure_rag.txt").read()
    rerank_prompt = open("prompts/rerank.txt").read()
    # react_prompt is a PromptTemplate defined in prompts/react_agent.py
    from prompts.react_agent import react_prompt
    logger.info("Prompts loaded successfully")
except Exception as e:
    logger.error(f"Failed to load prompts: {str(e)}", exc_info=True)
    st.error(f"Failed to load prompts: {str(e)}")
    st.stop()

with tab1:
    st.header("Pure RAG")
    logger.info("User accessed Pure RAG tab")
    if st.button("Build Index"):
        logger.info("User clicked Build Index button")
        with st.spinner("Building..."):
            try:
                build_vector_store()
                logger.info("Index rebuilt successfully")
                st.success("Index ready")
            except Exception as e:
                logger.error(f"Failed to build index: {str(e)}", exc_info=True)
                st.error(f"Failed to build index: {str(e)}")
    
    query = st.text_input("Query", "How to reduce S3 costs?")
    if st.button("Run Pure RAG"):
        logger.info(f"Running Pure RAG with query: {query}")
        try:
            docs = load_vectorstore().as_retriever(search_kwargs={"k": 3}).invoke(query)
            logger.info(f"Retrieved {len(docs)} documents")
            context = "\n\n".join([d.page_content for d in docs])
            answer = llm.invoke(pure_prompt.format(context=context, question=query)).content
            logger.info("Pure RAG query completed successfully")
            st.write(answer)
        except Exception as e:
            logger.error(f"Error in Pure RAG: {str(e)}", exc_info=True)
            st.error(f"Error: {str(e)}")

with tab2:
    st.header("RAG + Re-Ranking")
    logger.info("User accessed RAG + Re-Ranking tab")
    query = st.text_input("Query", "Optimize Azure Blob")
    if st.button("Run with Re-Rank"):
        logger.info(f"Running RAG + Re-Rank with query: {query}")
        try:
            docs = load_vectorstore().as_retriever(search_kwargs={"k": 10}).invoke(query)
            logger.info(f"Retrieved {len(docs)} documents, starting rerank...")
            ranked = llm_rerank(query, docs)
            logger.info(f"Reranking complete, using {len(ranked)} top documents")
            context = "\n\n".join([d.page_content for d in ranked])
            answer = llm.invoke(rerank_prompt.format(context=context, question=query)).content
            logger.info("RAG + Re-Rank query completed successfully")
            st.write(answer)
        except Exception as e:
            logger.error(f"Error in RAG + Re-Rank: {str(e)}", exc_info=True)
            st.error(f"Error: {str(e)}")

with tab3:
    st.header("ReAct Agent")
    logger.info("User accessed ReAct Agent tab")
    retriever_tool = load_vectorstore().as_retriever(search_kwargs={"k": 10}).as_tool(
        name="search_cost_knowledge",
        description="Search cloud cost knowledge base"
    )
    react_agent = create_react_agent(llm, [retriever_tool], react_prompt)
    executor = AgentExecutor(
        agent=react_agent, 
        tools=[retriever_tool], 
        verbose=True, 
        handle_parsing_errors=True, 
        max_iterations=10
    )
    logger.info("ReAct agent initialized")
    
    query = st.text_input("ReAct Query", "What is cheaper than S3 standard storage?")
    if st.button("Run ReAct"):
        logger.info(f"Running ReAct agent with query: {query}")
        try:
            result = executor.invoke({"input": query})
            logger.info("ReAct agent execution completed successfully")
            st.write(result["output"])
        except Exception as e:
            logger.error(f"Error in ReAct agent: {str(e)}", exc_info=True)
            st.error(f"Error: {str(e)}")

with tab4:
    st.header("🤖 AI Agentic Analysis (Ollama Local)")
    st.info("✅ This tab uses local Ollama LLM - No OpenAI API key required!")
    logger.info("User accessed Agentic Analysis tab")
    query = st.text_input("Cloud Optimization Request", "Optimize my S3 and Blob storage")
    if st.button("Run Agentic Analysis"):
        logger.info(f"Running agentic analysis with query: {query}")
        try:
            with st.spinner("🔄 Analyzing... (Cloud Architect → Report Writer → DOCX)"):
                path, summary = run_crew_analysis(query)
            logger.info(f"Agentic analysis completed successfully. Report: {path}")
            st.success("✅ Analysis Complete!")
            st.download_button(
                "📄 Download Report (DOCX)", 
                data=open(path, "rb").read(), 
                file_name=str(path).split("\\")[-1]
            )
            st.subheader("📋 Report Summary:")
            st.write(summary)
        except Exception as e:
            logger.error(f"Error in agentic analysis: {str(e)}", exc_info=True)
            st.error(f"❌ Error: {str(e)}")

logger.info("Application session ended")
