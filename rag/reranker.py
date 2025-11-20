from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from config import get_logger, LLM_MODEL, LLM_TEMPERATURE
import json
import re

logger = get_logger(__name__)

llm = ChatOllama(model=LLM_MODEL, temperature=LLM_TEMPERATURE)
logger.info(f"Initialized ChatOllama with model: {LLM_MODEL}")

rerank_prompt =  PromptTemplate(
    template=(
        "Score relevance 1-10. Output ONLY JSON: {\"scores\": [s1,s2,...]}.\n"
        "Query: {query}\nDocs:\n{docs}"
    ),
    input_variables=["query", "docs"],
)
rerank_chain = rerank_prompt | llm

def llm_rerank(query, docs):
    """Rerank documents based on query relevance using LLM scoring."""
    logger.info(f"Reranking {len(docs)} documents for query: {query[:100]}")
    try:
        if len(docs) <= 3:
            logger.debug(f"Only {len(docs)} documents, skipping reranking")
            return docs
        
        docs_text = "\n---\n".join([f"Doc {i+1}: {d.page_content[:300]}" for i, d in enumerate(docs)])
        logger.debug(f"Invoking rerank chain with {len(docs)} documents")
        response = rerank_chain.invoke({"query": query, "docs": docs_text})
        
        try:
            match = re.search(r'\{.*\}', response.content)
            scores = json.loads(match.group())["scores"]
            ranked = sorted(zip(scores, docs), key=lambda x: x[0], reverse=True)[:3]
            logger.info(f"Successfully reranked documents. Top scores: {[s for s, _ in ranked]}")
            return [d for _, d in ranked]
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse rerank response JSON: {str(e)}, returning top 3 original documents")
            return docs[:3]
    except Exception as e:
        logger.error(f"Error during reranking: {str(e)}", exc_info=True)
        return docs[:3]