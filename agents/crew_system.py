from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from rag.vector_store import load_vectorstore
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os
from datetime import datetime
from config import get_logger, LLM_MODEL, LLM_TEMPERATURE, RETRIEVER_K, REPORTS_DIR

logger = get_logger(__name__)

# ============================ LLM (Centralized) ============================
logger.info(f"Initializing LLM with model: {LLM_MODEL}, temperature: {LLM_TEMPERATURE}")
llm = LLM(model="llama3.2:3b", base_url="http://localhost:11434/v1")
os.environ["OPENAI_API_KEY"] = "sk-dummy-key-for-local-development"
logger.info("LLM initialization successful")

# ============================ Vector DB & Tool ============================
try:
    logger.info("Loading vector store for retriever...")
    vectorstore = load_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": RETRIEVER_K})
    logger.info(f"Retriever initialized with k={RETRIEVER_K}")
except Exception as e:
    logger.error(f"Failed to load vector store: {str(e)}", exc_info=True)
    raise

@tool
def retrieve_cloud_best_practices(query: str) -> str:
    """Retrieve cloud optimization best practices and pricing information from knowledge base"""
    logger.info(f"Tool called: retrieve_cloud_best_practices with query: {query[:100]}")
    try:
        docs = retriever.invoke(query)
        logger.info(f"Retrieved {len(docs)} documents")
        result = "\n\n---\n\n".join([f"Source: {doc.metadata.get('source','Unknown')}\n{doc.page_content}" for doc in docs])
        logger.debug(f"Result length: {len(result)} characters")
        return result
    except Exception as e:
        logger.error(f"Error in retrieve_cloud_best_practices: {str(e)}", exc_info=True)
        raise

# ============================ Agents ============================
logger.info("Initializing agents...")
cloud_architect = Agent(
    role="Senior Cloud FinOps Architect",
    goal="Maximize cloud cost savings while maintaining performance and reliability",
    backstory="""You have 15+ years optimizing AWS, Azure, and GCP for Fortune 500 companies.
    You know every discount model (RIs, Savings Plans, Spot, Committed Use),
    new instance families (Graviton, Ampere, Azure HBv4, etc.), and serverless options.
    You always cite sources and calculate estimated savings.""",
    tools=[retrieve_cloud_best_practices],
    llm=llm,
    verbose=True,
    allow_delegation=False
)
logger.info("Cloud Architect agent initialized")

report_writer = Agent(
    role="Executive Cloud Optimization Report Writer",
    goal="Create board-room ready documentation with clear savings and roadmap",
    backstory="Expert at turning technical recommendations into compelling business documents.",
    llm=llm,
    verbose=True,
    allow_delegation=False
)
logger.info("Report Writer agent initialized")

# ============================ Tasks ============================
logger.info("Initializing tasks...")
analyze_task = Task(
    description="""
    Analyze the provided cloud infrastructure and spend.
    User Input: {user_input}
    Use ReAct: retrieve → search latest pricing → reason → recommend.
    Output structured JSON-like text with:
    - current_issues[]
    - recommendations[] (action, service, estimated_monthly_savings_usd, priority)
    - total_potential_savings_usd
    - quick_wins[], medium_term[], long_term[]
    """,
    expected_output="Structured optimization findings ready for reporting",
    agent=cloud_architect
)

final_report_task = Task(
    description="""
    Generate a professional, executive-level cloud optimization report in *Markdown first*.
    Then, the system will convert it to a downloadable Word document.
    Include:
    - Company-ready title with date
    - Matched Data from the trained vector store
    - Executive Summary with total savings
    - Savings Breakdown Table
    - Prioritized Roadmap (Quick Wins → Medium → Strategic)
    - Risks & Next Steps
    """,
    expected_output="Final polished Markdown report",
    agent=report_writer,
    context=[analyze_task]
)

# ============================ Crew ============================
logger.info("Initializing CrewAI...")
crew = Crew(
    agents=[cloud_architect, report_writer],
    tasks=[analyze_task, final_report_task],
    process=Process.sequential,
    llm = llm,
    verbose=True,
    memory=True
)
logger.info("Crew initialized successfully")

# ============================ DOCX Generation Function ============================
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

        title_style = doc.styles.add_style('CustomTitle', WD_STYLE_TYPE.PARAGRAPH)
        title_style.font.size = Pt(24)
        title_style.font.bold = True
        title_style.font.color.rgb = RGBColor(0, 82, 155)
        title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

        heading1 = doc.styles['Heading 1']
        heading1.font.color.rgb = RGBColor(0, 82, 155)
        heading1.font.size = Pt(18)

        doc.add_paragraph(f"Cloud Infrastructure Optimization Report\n{datetime.now().strftime('%B %d, %Y')}", style='CustomTitle')
        doc.add_paragraph("Generated by AI-Powered FinOps Agent", 'Subtitle').alignment = WD_ALIGN_PARAGRAPH.CENTER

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
            if line.startswith('# '):
                doc.add_paragraph(line[2:], style='Title')
            elif line.startswith('## '):
                doc.add_heading(line[3:], level=1)
            elif line.startswith('### '):
                doc.add_heading(line[4:], level=2)
            elif line.startswith('|') and '|' in line[1:]:
                if not in_table:
                    columns = [c.strip() for c in line.split('|') if c.strip()]
                    table = doc.add_table(rows=1, cols=len(columns))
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
            elif line == '':
                if in_table:
                    in_table = False
                    table = None
            else:
                if in_table:
                    continue
                p = doc.add_paragraph(line)
                if "savings" in line.lower() and "$" in line:
                    run = p.runs[0]
                    run.bold = True
                    run.font.color.rgb = RGBColor(0, 128, 0)

        footer = sections[0].footer
        para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        para.text = "Confidential | Generated by AI System | xAI FinOps Agent"
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        if not filename:
            filename = REPORTS_DIR / f"Cloud_Optimization_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
        
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        doc.save(str(filename))
        logger.info(f"Successfully created DOCX report: {filename}")
        return filename
    except Exception as e:
        logger.error(f"Error creating professional DOCX: {str(e)}", exc_info=True)
        raise

# ============================ Run Crew + Generate DOCX ============================
def run_crew_analysis(user_query: str):
    """Run crew analysis and generate report."""
    logger.info(f"Starting crew analysis for query: {user_query}")
    try:
        logger.info("Kicking off crew tasks...")
        result = crew.kickoff(inputs={"user_input": user_query})
        logger.info("Crew tasks completed successfully")
        
        logger.info("Generating DOCX report from crew output...")
        docx_path = create_professional_docx(str(result))
        logger.info(f"Analysis complete. Report saved to: {docx_path}")
        return docx_path, str(result)
    except Exception as e:
        logger.error(f"Error in run_crew_analysis: {str(e)}", exc_info=True)
        raise