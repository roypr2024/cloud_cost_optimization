"""
Simplified agent system using Ollama directly without CrewAI's OpenAI requirement.
This avoids the OpenAI authentication error completely.
"""

import os
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from rag.vector_store import load_vectorstore
from config import get_logger, LLM_MODEL, LLM_TEMPERATURE, RETRIEVER_K, REPORTS_DIR

logger = get_logger(__name__)

# ============================ LLM (Centralized) ============================
logger.info(f"Initializing LLM with model: {LLM_MODEL}, temperature: {LLM_TEMPERATURE}")
llm = ChatOllama(model=LLM_MODEL, temperature=LLM_TEMPERATURE)
logger.info("LLM initialization successful (Ollama local - no OpenAI needed)")

# ============================ Vector DB & Retriever ============================
try:
    logger.info("Loading vector store for retriever...")
    vectorstore = load_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": RETRIEVER_K})
    logger.info(f"Retriever initialized with k={RETRIEVER_K}")
except Exception as e:
    logger.error(f"Failed to load vector store: {str(e)}", exc_info=True)
    raise

def retrieve_cloud_best_practices(query: str) -> str:
    """Retrieve cloud optimization best practices and pricing information from knowledge base"""
    logger.info(f"Retrieving documents for query: {query[:100]}")
    try:
        docs = retriever.invoke(query)
        logger.info(f"Retrieved {len(docs)} documents")
        result = "\n\n---\n\n".join([f"Source: {doc.metadata.get('source','Unknown')}\n{doc.page_content}" for doc in docs])
        logger.debug(f"Result length: {len(result)} characters")
        return result
    except Exception as e:
        logger.error(f"Error in retrieve_cloud_best_practices: {str(e)}", exc_info=True)
        raise

# ============================ AGENT PROMPTS ============================
CLOUD_ARCHITECT_PROMPT = PromptTemplate(
    input_variables=["user_input", "knowledge"],
    template="""You are a Senior Cloud FinOps Architect with 15+ years optimizing AWS, Azure, and GCP for Fortune 500 companies.
You know every discount model (RIs, Savings Plans, Spot, Committed Use), new instance families, and serverless options.

Based on the knowledge base below, analyze this cloud optimization request and provide detailed recommendations:

USER REQUEST: {user_input}

KNOWLEDGE BASE:
{knowledge}

Provide structured recommendations including:
- Current issues identified
- Specific recommendations with estimated savings
- Priority levels (quick wins, medium-term, long-term)
- Total potential monthly savings estimate
- Action items with implementation steps

Be specific with numbers and cite sources from the knowledge base."""
)

REPORT_WRITER_PROMPT = PromptTemplate(
    input_variables=["analysis"],
    template="""You are an Executive Cloud Optimization Report Writer. 
Create a professional, board-room ready cloud optimization report in Markdown format.

Based on this analysis:
{analysis}

Generate a comprehensive report with:
1. Executive Summary with key savings figures
2. Current State Assessment
3. Recommended Optimizations (organized by priority)
4. Implementation Roadmap (Quick Wins → Medium-term → Strategic)
5. Cost/Benefit Analysis
6. Risk Assessment
7. Next Steps and Timeline

Use Markdown formatting with tables for comparisons."""
)

# ============================ AGENT FUNCTIONS (No CrewAI) ============================
def run_cloud_architect_analysis(user_query: str) -> str:
    """Cloud Architect analyzes the optimization request."""
    logger.info(f"Cloud Architect: Starting analysis for query: {user_query}")
    try:
        # Retrieve relevant knowledge
        knowledge = retrieve_cloud_best_practices(user_query)
        logger.info("Cloud Architect: Knowledge retrieved, generating analysis...")
        
        # Create chain
        chain = CLOUD_ARCHITECT_PROMPT | llm | StrOutputParser()
        
        # Generate analysis
        analysis = chain.invoke({
            "user_input": user_query,
            "knowledge": knowledge
        })
        
        logger.info("Cloud Architect: Analysis completed successfully")
        return analysis
    except Exception as e:
        logger.error(f"Cloud Architect: Error during analysis: {str(e)}", exc_info=True)
        raise

def run_report_writer(analysis: str) -> str:
    """Report Writer creates a professional report from the analysis."""
    logger.info("Report Writer: Starting report generation...")
    try:
        # Create chain
        chain = REPORT_WRITER_PROMPT | llm | StrOutputParser()
        
        # Generate report
        report = chain.invoke({"analysis": analysis})
        
        logger.info("Report Writer: Report generated successfully")
        return report
    except Exception as e:
        logger.error(f"Report Writer: Error during report generation: {str(e)}", exc_info=True)
        raise

# ============================ DOCX GENERATION ============================
def create_professional_docx(markdown_content: str, filename: str = None):
    """Create a professional Word document from markdown content."""
    logger.info("Starting professional DOCX creation...")
    try:
        doc = Document()
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(0.8)
            section.bottom_margin = Inches(0.8)
            section.left_margin = Inches(0.8)
            section.right_margin = Inches(0.8)

        # Configure styles
        heading1 = doc.styles['Heading 1']
        heading1.font.color.rgb = RGBColor(0, 82, 155)
        heading1.font.size = Pt(18)

        # Add title
        title = doc.add_heading("Cloud Infrastructure Optimization Report", level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle = doc.add_paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}")
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.runs[0].bold = True

        # Add logo if exists
        if os.path.exists("logo.png"):
            logger.debug("Adding logo.png to document")
            doc.add_picture("logo.png", width=Inches(2.0))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph()

        logger.info("Processing markdown content...")
        lines = markdown_content.split('\n')
        in_table = False
        table = None
        
        for line in lines:
            line = line.strip()
            if not line:
                if in_table:
                    in_table = False
                    table = None
                continue
                
            if line.startswith('# '):
                doc.add_heading(line[2:], level=0)
            elif line.startswith('## '):
                doc.add_heading(line[3:], level=1)
            elif line.startswith('### '):
                doc.add_heading(line[4:], level=2)
            elif line.startswith('#### '):
                doc.add_heading(line[5:], level=3)
            elif line.startswith('|') and '|' in line[1:]:
                if not in_table:
                    columns = [c.strip() for c in line.split('|') if c.strip()]
                    table = doc.add_table(rows=1, cols=len(columns))
                    table.style = 'Light Grid Accent 1'
                    hdr = table.rows[0].cells
                    for i, col in enumerate(columns):
                        hdr[i].text = col
                        hdr[i].paragraphs[0].runs[0].bold = True
                    in_table = True
                else:
                    cells = [c.strip() for c in line.split('|') if c.strip()]
                    if len(cells) > 1:
                        row = table.add_row().cells
                        for i, cell in enumerate(cells):
                            if i < len(row):
                                row[i].text = cell
            else:
                if not in_table:
                    p = doc.add_paragraph(line)
                    # Highlight savings
                    if "savings" in line.lower() and "$" in line:
                        for run in p.runs:
                            run.bold = True
                            run.font.color.rgb = RGBColor(0, 128, 0)

        # Add footer
        footer = sections[0].footer
        para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        para.text = "Confidential | Generated by AI-Powered Cloud Optimization System"
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Save file
        if not filename:
            filename = REPORTS_DIR / f"Cloud_Optimization_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
        
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        doc.save(str(filename))
        logger.info(f"Successfully created DOCX report: {filename}")
        return filename
    except Exception as e:
        logger.error(f"Error creating professional DOCX: {str(e)}", exc_info=True)
        raise

# ============================ MAIN ANALYSIS FUNCTION ============================
def run_crew_analysis(user_query: str):
    """Run complete analysis pipeline: Architect → Report Writer → DOCX."""
    logger.info(f"Starting crew analysis for query: {user_query}")
    try:
        # Stage 1: Cloud Architect Analysis
        logger.info("STAGE 1: Running Cloud Architect analysis...")
        analysis = run_cloud_architect_analysis(user_query)
        logger.info("STAGE 1 complete ✓")
        
        # Stage 2: Report Writer
        logger.info("STAGE 2: Running Report Writer...")
        report = run_report_writer(analysis)
        logger.info("STAGE 2 complete ✓")
        
        # Stage 3: Generate DOCX
        logger.info("STAGE 3: Generating DOCX report...")
        docx_path = create_professional_docx(report)
        logger.info("STAGE 3 complete ✓")
        
        logger.info(f"Analysis complete. Report saved to: {docx_path}")
        return docx_path, report
    except Exception as e:
        logger.error(f"Error in run_crew_analysis: {str(e)}", exc_info=True)
        raise
