from langchain_core.tools import tool
from rag.vector_store import load_vectorstore
from rag.reranker import llm_rerank
from langchain_ollama import ChatOllama

llm = ChatOllama(model="llama3.2:3b", temperature=0.1)
vectorstore = load_vectorstore()
retriever = vectorstore.as_retriever(search_kwargs={"k": 10})

@tool
def search_cost_knowledge(query: str) -> str:
    """Search cloud cost knowledge base."""
    docs = retriever.invoke(query)
    docs = llm_rerank(query, docs)
    return "\n\n".join([d.page_content for d in docs])

@tool
def generate_pdf_report(content: str) -> str:
    """Generate PDF report."""
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    import os
    os.makedirs("reports", exist_ok=True)
    c = canvas.Canvas("reports/latest_report.pdf", pagesize=letter)
    c.drawString(100, 800, "Cloud Cost Optimization Report")
    y = 750
    for line in content.split("\n")[:30]:
        c.drawString(100, y, line[:100])
        y -= 20
    c.save()
    return "reports/latest_report.pdf generated"