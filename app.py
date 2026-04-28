import streamlit as st
import os
import tempfile
import json
import base64
from typing import List, Dict, Any
import plotly.graph_objects as go
import networkx as nx
from datetime import datetime
import time

# Import our custom modules
from config.settings import *
from utils.pdf_utils import PDFProcessor
from utils.ner_utils import SkillExtractor
from utils.embedding_utils import EmbeddingGenerator
from utils.visualization import ResumeVisualizer
from utils.resume_builder import ResumeBuilder
from utils.resume_builder_integration import create_enhanced_tab5
from utils.logger import (
    setup_logger, get_logger, log_workflow_start, log_workflow_end,
    log_user_action, log_system_info, cleanup_old_logs
)

# Import LangGraph agents
from agents.pdf_parser import PDFParserAgent
from agents.ner_agent import NERAgent
from agents.embedding_agent import EmbeddingAgent
from agents.storage_agent import StorageAgent
from agents.search_agent import SearchAgent
from agents.scoring_agent import ScoringAgent

# Import LangGraph components
from langgraph.graph import StateGraph, END
import chromadb
from chromadb.config import Settings

# Langsmith part
from dotenv import load_dotenv
from langsmith import Client
from langsmith.run_helpers import traceable

# Initialize logging
logger = setup_logger("resume_builder_app")
log_system_info(logger)

# Initialize components
pdf_processor = PDFProcessor()
skill_extractor = SkillExtractor()
embedding_generator = EmbeddingGenerator()
visualizer = ResumeVisualizer()
resume_builder = ResumeBuilder()
@traceable(name="component_initialization", tags=["startup", "components"])
def initialize_components_with_background_tracking():
    """Initialize components with background LangSmith tracking."""
    
    init_start = time.time()
    
    try:
        components = {}
        
        # Initialize components (replace with your actual component classes)
        components['pdf_processor'] = "PDFProcessor()"  # Replace with actual class
        components['skill_extractor'] = "SkillExtractor()"  # Replace with actual class
        components['embedding_generator'] = "EmbeddingGenerator()"  # Replace with actual class
        components['visualizer'] = "ResumeVisualizer()"  # Replace with actual class
        components['resume_builder'] = "ResumeBuilder()"  # Replace with actual class
        
        init_time = time.time() - init_start
        
        return {
            "components": components,
            "_metadata": {
                "initialization_type": "system_components",
                "timestamp": datetime.now().isoformat(),
                "initialization_results": {
                    "total_time_seconds": init_time,
                    "components_loaded": len(components),
                    "component_names": list(components.keys()),
                    "success": True
                }
            }
        }
        
    except Exception as e:
        raise Exception(f"Component initialization failed: {str(e)}")


# Initialize agents
pdf_parser_agent = PDFParserAgent()
ner_agent = NERAgent()
embedding_agent = EmbeddingAgent()
storage_agent = StorageAgent()
search_agent = SearchAgent()
scoring_agent = ScoringAgent()
@traceable(name="agent_initialization", tags=["startup", "agents", "langgraph"])
def initialize_agents_with_background_tracking():
    """Initialize LangGraph agents with background tracking."""
    
    init_start = time.time()
    
    try:
        agents = {}
        
        # Initialize agents (replace with your actual agent classes)
        agents['pdf_parser_agent'] = "PDFParserAgent()"  # Replace with actual class
        agents['ner_agent'] = "NERAgent()"  # Replace with actual class
        agents['embedding_agent'] = "EmbeddingAgent()"  # Replace with actual class
        agents['storage_agent'] = "StorageAgent()"  # Replace with actual class
        agents['search_agent'] = "SearchAgent()"  # Replace with actual class
        agents['scoring_agent'] = "ScoringAgent()"  # Replace with actual class
        
        init_time = time.time() - init_start
        
        return {
            "agents": agents,
            "_metadata": {
                "initialization_type": "langgraph_agents",
                "timestamp": datetime.now().isoformat(),
                "agent_framework": "langgraph",
                "initialization_results": {
                    "total_time_seconds": init_time,
                    "agents_loaded": len(agents),
                    "agent_names": list(agents.keys()),
                    "success": True
                }
            }
        }
        
    except Exception as e:
        raise Exception(f"Agent initialization failed: {str(e)}")


# Initialize ChromaDB with in-memory client to avoid conflicts
chroma_client = chromadb.Client()

load_dotenv()
def initialize_langsmith_silently():
    """Initialize LangSmith in background without affecting UI."""
    
    # Get environment variables
    api_key = os.getenv("LANGCHAIN_API_KEY")
    project = os.getenv("LANGCHAIN_PROJECT", "resume-matcher-project")
    endpoint = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
    
    if not api_key:
        # Silent initialization - no error messages to UI
        return None
    
    try:
        # Set required environment variables for LangChain tracing
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_API_KEY"] = api_key
        os.environ["LANGCHAIN_PROJECT"] = project
        os.environ["LANGCHAIN_ENDPOINT"] = endpoint
        
        # Initialize client silently
        client = Client(api_key=api_key, api_url=endpoint)
        
        # Test connection silently
        try:
            list(client.list_projects(limit=1))
            return client
        except:
            return None
            
    except:
        return None

# Initialize LangSmith silently at startup
langsmith_client = initialize_langsmith_silently()

# initialize components and agents
components = initialize_components_with_background_tracking()
agents = initialize_agents_with_background_tracking()



# Background test function (runs silently)
@traceable(name="background_system_check", tags=["system", "startup", "background"])
def silent_system_check():
    """Silent system check with background LangSmith tracking."""
    try:
        # Return metadata instead of using tracing.set_metadata
        return {
            "status": "success",
            "check_type": "system_startup",
            "timestamp": datetime.now().isoformat(),
            "langsmith_enabled": langsmith_client is not None,
            "app_version": "2.0"
        }
    except:
        return {"status": "silent_failure"}

# Run silent check if LangSmith is available
if langsmith_client:
    silent_system_check()

# def create_langgraph_workflow():
#     """Create the LangGraph workflow for resume matching."""
    
#     # Create the workflow graph with dictionary state
#     workflow = StateGraph(dict)
    
#     # Add nodes
#     workflow.add_node("parse_resumes", pdf_parser_agent.get_agent_node())
#     workflow.add_node("extract_job_skills", ner_agent.get_job_skills_node())
#     workflow.add_node("extract_resume_skills", ner_agent.get_resume_skills_node())
#     workflow.add_node("analyze_skill_matches", ner_agent.get_skill_analysis_node())
#     workflow.add_node("generate_resume_embeddings", embedding_agent.get_resume_embeddings_node())
#     workflow.add_node("generate_job_embedding", embedding_agent.get_job_embeddings_node())
#     workflow.add_node("initialize_storage", storage_agent.get_initialization_node())
#     workflow.add_node("store_resume_embeddings", storage_agent.get_resume_storage_node())
#     workflow.add_node("store_job_embedding", storage_agent.get_job_storage_node())
#     workflow.add_node("perform_search", search_agent.get_semantic_search_node())
#     workflow.add_node("calculate_scores", scoring_agent.get_detailed_scoring_node())
#     workflow.add_node("generate_recommendations", scoring_agent.get_recommendations_node())
    
#     # Add validation nodes
#     workflow.add_node("validate_parsing", pdf_parser_agent.get_validation_node())
#     workflow.add_node("validate_skills", ner_agent.get_validation_node())
#     workflow.add_node("validate_embeddings", embedding_agent.get_validation_node())
#     workflow.add_node("validate_storage", storage_agent.get_validation_node())
#     workflow.add_node("validate_search", search_agent.get_validation_node())
#     workflow.add_node("validate_scoring", scoring_agent.get_validation_node())
    
#     # Define the workflow edges
#     workflow.set_entry_point("parse_resumes")
    
#     # Main workflow path
#     workflow.add_edge("parse_resumes", "validate_parsing")
#     workflow.add_edge("validate_parsing", "extract_job_skills")
#     workflow.add_edge("extract_job_skills", "extract_resume_skills")
#     workflow.add_edge("extract_resume_skills", "analyze_skill_matches")
#     workflow.add_edge("analyze_skill_matches", "validate_skills")
#     workflow.add_edge("validate_skills", "generate_resume_embeddings")
#     workflow.add_edge("generate_resume_embeddings", "generate_job_embedding")
#     workflow.add_edge("generate_job_embedding", "validate_embeddings")
#     workflow.add_edge("validate_embeddings", "initialize_storage")
#     workflow.add_edge("initialize_storage", "store_resume_embeddings")
#     workflow.add_edge("store_resume_embeddings", "store_job_embedding")
#     workflow.add_edge("store_job_embedding", "validate_storage")
#     workflow.add_edge("validate_storage", "perform_search")
#     workflow.add_edge("perform_search", "validate_search")
#     workflow.add_edge("validate_search", "calculate_scores")
#     workflow.add_edge("calculate_scores", "generate_recommendations")
#     workflow.add_edge("generate_recommendations", "validate_scoring")
#     workflow.add_edge("validate_scoring", END)
    
#     # Compile the workflow
#     app = workflow.compile()
    
#     return app

@traceable(name="langgraph_workflow_creation_simple", tags=["workflow", "langgraph", "graph-creation"])
def create_langgraph_workflow_simple():
    """Simplified version - create LangGraph workflow with basic tracking."""
    
    creation_start = time.time()
    
    try:
        # Create workflow
        workflow = StateGraph(dict)
        
        # Add nodes
        nodes = [
            ("parse_resumes", pdf_parser_agent.get_agent_node()),
            ("extract_job_skills", ner_agent.get_job_skills_node()),
            ("extract_resume_skills", ner_agent.get_resume_skills_node()),
            ("analyze_skill_matches", ner_agent.get_skill_analysis_node()),
            ("generate_resume_embeddings", embedding_agent.get_resume_embeddings_node()),
            ("generate_job_embedding", embedding_agent.get_job_embeddings_node()),
            ("initialize_storage", storage_agent.get_initialization_node()),
            ("store_resume_embeddings", storage_agent.get_resume_storage_node()),
            ("store_job_embedding", storage_agent.get_job_storage_node()),
            ("perform_search", search_agent.get_semantic_search_node()),
            ("calculate_scores", scoring_agent.get_detailed_scoring_node()),
            ("generate_recommendations", scoring_agent.get_recommendations_node()),
            ("validate_parsing", pdf_parser_agent.get_validation_node()),
            ("validate_skills", ner_agent.get_validation_node()),
            ("validate_embeddings", embedding_agent.get_validation_node()),
            ("validate_storage", storage_agent.get_validation_node()),
            ("validate_search", search_agent.get_validation_node()),
            ("validate_scoring", scoring_agent.get_validation_node())
        ]
        
        for node_name, node_func in nodes:
            workflow.add_node(node_name, node_func)
        
        # Set entry point
        workflow.set_entry_point("parse_resumes")
        
        # Add edges
        edges = [
            ("parse_resumes", "validate_parsing"),
            ("validate_parsing", "extract_job_skills"),
            ("extract_job_skills", "extract_resume_skills"),
            ("extract_resume_skills", "analyze_skill_matches"),
            ("analyze_skill_matches", "validate_skills"),
            ("validate_skills", "generate_resume_embeddings"),
            ("generate_resume_embeddings", "generate_job_embedding"),
            ("generate_job_embedding", "validate_embeddings"),
            ("validate_embeddings", "initialize_storage"),
            ("initialize_storage", "store_resume_embeddings"),
            ("store_resume_embeddings", "store_job_embedding"),
            ("store_job_embedding", "validate_storage"),
            ("validate_storage", "perform_search"),
            ("perform_search", "validate_search"),
            ("validate_search", "calculate_scores"),
            ("calculate_scores", "generate_recommendations"),
            ("generate_recommendations", "validate_scoring"),
            ("validate_scoring", END)
        ]
        
        for source, target in edges:
            workflow.add_edge(source, target)
        
        # Compile workflow
        app = workflow.compile()
        
        creation_time = time.time() - creation_start
        
        # LangSmith will automatically capture this return value
        return app
        
    except Exception as e:
        # LangSmith will capture this exception automatically
        raise Exception(f"Workflow creation failed: {str(e)} (after {time.time() - creation_start:.2f}s)")

@traceable(name="streamlit_session", tags=["ui", "session", "background"])
def track_streamlit_session():
    """Track Streamlit session in background without affecting UI."""
    
    try:
        # Try to import streamlit to get version
        import streamlit as st
        streamlit_version = st.__version__
    except ImportError:
        streamlit_version = "unknown"
    
    return {
        "session_type": "streamlit_web_app",
        "session_start": datetime.now().isoformat(),
        "streamlit_version": streamlit_version,
        "langsmith_mode": "background_tracking",
        "ui_unchanged": True,
        "tracking": "active"
    }

@traceable(name="user_action", tags=["user-interaction", "ui-action"])
def track_user_action_silently(action_name: str, **metadata):
    """Track user actions silently in background."""
    if langsmith_client:
        try:
            return {
                "action": action_name,
                "timestamp": datetime.now().isoformat(),
                "metadata": metadata,
                "tracking_status": "success"
            }
        except:
            return {"tracking_status": "silent_failure"}
    return {"tracking_status": "langsmith_not_available"}

@traceable(
    name="complete_resume_workflow",
    tags=["workflow", "resume-matching", "production"]
)
def process_resume_matching_with_background_tracking(resume_files, job_description):
    """Your existing process_resume_matching function with background LangSmith tracking."""
    
    workflow_start = time.time()
    
    # Create metadata dictionary for this run
    run_metadata = {
        "workflow_id": f"workflow_{int(time.time())}",
        "session_id": f"session_{hash(str(resume_files) + job_description) % 10000}",
        "files_metadata": [
            {"name": getattr(f, 'name', 'unknown'), "size": getattr(f, 'size', 0)} 
            for f in resume_files
        ],
        "job_description_stats": {
            "length": len(job_description),
            "words": len(job_description.split()),
            "lines": len(job_description.split('\n'))
        },
        "start_timestamp": datetime.now().isoformat()
    }
    
    try:
        # Your existing workflow creation and execution code
        # Create workflow
        workflow_app = create_langgraph_workflow_simple()
        
        # Prepare state  
        initial_state= {
            "uploaded_files": resume_files,
            "job_description": job_description,
            "parsed_resumes": [],
            "job_skills": [],
            "resume_skills": [],
            "skill_analysis": [],
            "resume_embeddings": [],
            "job_embedding": None,
            "search_results": [],
            "scoring_results": [],
            "workflow_status": {
                "parse_resumes": {"completed": False, "duration": "N/A"},
                "extract_skills": {"completed": False, "duration": "N/A"},
                "generate_embeddings": {"completed": False, "duration": "N/A"},
                "store_data": {"completed": False, "duration": "N/A"},
                "search_matching": {"completed": False, "duration": "N/A"},
                "score_results": {"completed": False, "duration": "N/A"}
            },
            "errors": [],
            "logs": []
        }
        
        # Execute workflow
        result = workflow_app.invoke(initial_state)
        
        # Calculate final metrics
        execution_time = time.time() - workflow_start
        
        # Add execution summary to result for LangSmith
        result["_langsmith_metadata"] = {
            **run_metadata,
            "execution_summary": {
                "total_time_seconds": execution_time,
                "end_timestamp": datetime.now().isoformat(),
                "status": "completed",
                "results_summary": {
                    "parsed_resumes": len(result.get('parsed_resumes', [])),
                    "job_skills": len(result.get('job_skills', [])),
                    "resume_skills": len(result.get('resume_skills', [])),
                    "embeddings": len(result.get('resume_embeddings', [])),
                    "scores": len(result.get('scoring_results', [])),
                    "errors": len(result.get('errors', []))
                }
            }
        }
        
        return result
        
    except Exception as e:
        # Return error information for LangSmith
        return {
            "errors": [str(e)],
            "_langsmith_metadata": {
                **run_metadata,
                "error_details": {
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                    "failed_after_seconds": time.time() - workflow_start,
                    "failure_timestamp": datetime.now().isoformat()
                }
            }
        }

# def process_resume_matching(resume_files: List, job_description: str) -> Dict[str, Any]:
#     """Process resume matching using the LangGraph workflow."""
    
#     # Log workflow start
#     log_workflow_start(logger, "Resume Matching Workflow", 
#                       resume_count=len(resume_files),
#                       job_description_length=len(job_description))
    
#     # Log user action
#     log_user_action(logger, "Started resume matching", 
#                    files_uploaded=len(resume_files))
    
#     # Create the workflow
#     logger.info("🔧 Creating LangGraph workflow...")
#     workflow_app = create_langgraph_workflow()
#     logger.info("✅ LangGraph workflow created successfully")
    
#     # Prepare initial state
#     logger.info("📋 Preparing initial state...")
#     initial_state = {
#         "uploaded_files": resume_files,
#         "job_description": job_description,
#         "parsed_resumes": [],
#         "job_skills": [],
#         "resume_skills": [],
#         "skill_analysis": [],
#         "resume_embeddings": [],
#         "job_embedding": None,
#         "search_results": [],
#         "scoring_results": [],
#         "workflow_status": {
#             "parse_resumes": {"completed": False, "duration": "N/A", "start_time": None, "end_time": None},
#             "extract_skills": {"completed": False, "duration": "N/A", "start_time": None, "end_time": None},
#             "generate_embeddings": {"completed": False, "duration": "N/A", "start_time": None, "end_time": None},
#             "store_data": {"completed": False, "duration": "N/A", "start_time": None, "end_time": None},
#             "search_matching": {"completed": False, "duration": "N/A", "start_time": None, "end_time": None},
#             "score_results": {"completed": False, "duration": "N/A", "start_time": None, "end_time": None}
#         },
#         "errors": [],
#         "logs": []
#     }
    
#     logger.info("✅ Initial state prepared")
    
#     # Run the workflow
#     try:
#         logger.info("🔄 Invoking LangGraph workflow...")
#         start_time = time.time()
        
#         result = workflow_app.invoke(initial_state)
        
#         end_time = time.time()
#         total_duration = end_time - start_time
        
#         # Log workflow completion with detailed results
#         log_workflow_end(logger, "Resume Matching Workflow", total_duration,
#                         parsed_resumes=len(result.get('parsed_resumes', [])),
#                         job_skills=len(result.get('job_skills', [])),
#                         resume_skills=len(result.get('resume_skills', [])),
#                         resume_embeddings=len(result.get('resume_embeddings', [])),
#                         job_embedding="Yes" if result.get('job_embedding') else "No",
#                         search_results=len(result.get('search_results', [])),
#                         scoring_results=len(result.get('scoring_results', [])),
#                         errors=len(result.get('errors', [])))
        
#         # Log any errors
#         if result.get('errors'):
#             logger.error("❌ Errors encountered:")
#             for error in result['errors']:
#                 logger.error(f"  - {error}")
        
#         return result
        
#     except Exception as e:
#         logger.error(f"❌ Error in workflow execution: {str(e)}")
#         logger.error(f"Exception type: {type(e).__name__}")
#         import traceback
#         logger.error(f"Traceback: {traceback.format_exc()}")
#         return {"errors": [str(e)]}

def main():
    """Main Streamlit application."""
    if langsmith_client:
        track_streamlit_session()

    # Log application start
    logger.info("🚀 Starting AI-Powered Resume Builder Application")
    
    st.set_page_config(
        page_title="AI-Powered Resume Builder & Job Matcher",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AI-Powered Resume Builder & Job Matcher</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            help="Enter your Google Gemini API key"
        )
        
        if api_key:
            os.environ["GOOGLE_API_KEY"] = api_key
        
        # Settings
        st.subheader("Settings")
        max_files = st.slider("Max Resume Files", 1, 50, 20)
        top_k = st.slider("Top K Results", 1, 20, 5)
        similarity_threshold = st.slider("Similarity Threshold", 0.0, 1.0, 0.7, 0.05)
        
        # Workflow visualization
        st.subheader("🔄 Workflow Status")
        workflow_status = st.empty()
    
    # Main content
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📤 Upload & Match", "📊 Results", "🔍 Analysis", "📈 Workflow", "📝 Resume Builder"])
    
    with tab1:
        st.markdown('<h2 class="section-header">Upload Resumes & Job Description</h2>', unsafe_allow_html=True)
        
        # File upload
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📄 Resume Upload")
            uploaded_files = st.file_uploader(
                "Upload Resume PDFs",
                type=["pdf"],
                accept_multiple_files=True,
                help="Upload multiple PDF resumes (max 20 files)"
            )
            track_user_action_silently("files_uploaded", count=len(uploaded_files))

            if uploaded_files:
                st.success(f"✅ Uploaded {len(uploaded_files)} resume(s)")
                
                # Display file info
                for i, file in enumerate(uploaded_files):
                    st.write(f"📎 {file.name} ({file.size} bytes)")
        
        with col2:
            st.subheader("💼 Job Description")
            job_description = st.text_area(
                "Enter Job Description",
                height=300,
                placeholder="Paste the job description here...",
                help="Enter the complete job description for matching"
            )
            track_user_action_silently("job_description_entered", length=len(job_description))

        
        # Process button
        if st.button("🚀 Start Resume Matching", type="primary", use_container_width=True):
            track_user_action_silently("matching_started")
            if not uploaded_files:
                st.error("Please upload at least one resume file.")
                logger.warning("❌ No resume files uploaded")
            elif not job_description.strip():
                st.error("Please enter a job description.")
                logger.warning("❌ No job description provided")
            elif not api_key:
                st.error("Please enter your Gemini API key.")
                logger.warning("❌ No API key provided")
            else:
                # Log user action
                log_user_action(logger, "Started resume matching", 
                              files_count=len(uploaded_files),
                              job_description_length=len(job_description))
                
                with st.spinner("🔄 Processing resumes and matching..."):
                    # Process the matching
                    # result = process_resume_matching(uploaded_files, job_description)
                    result = process_resume_matching_with_background_tracking(uploaded_files, job_description)

                    if "errors" in result and result["errors"]:
                        st.error("❌ Processing failed:")
                        for error in result["errors"]:
                            st.error(f"- {error}")
                        logger.error(f"❌ Processing failed with {len(result['errors'])} errors")
                    else:
                        st.success("✅ Processing completed successfully!")
                        logger.info("✅ Processing completed successfully")
                        
                        # Debug: Show what keys are available
                        st.info(f"📊 Available result keys: {list(result.keys())}")
                        
                        # Convert workflow results to the format expected by the UI
                        if result.get("detailed_scores") and result.get("recommendations"):
                            # Use real results from the workflow
                            scoring_results = []
                            
                            # Debug: Show the actual data
                            st.info(f"📊 Detailed scores count: {len(result['detailed_scores'])}")
                            st.info(f"📊 Recommendations count: {len(result['recommendations'])}")
                            
                            # Extract job skills once from the job description for consistent analysis
                            job_skills = result.get("job_skills", [])
                            if not job_skills:
                                # If job skills are not available, try to extract from job requirements
                                job_requirements = result.get("job_requirements", {})
                                if job_requirements and isinstance(job_requirements, dict):
                                    job_skills = job_requirements.get("skills", [])
                            
                            # Ensure job_skills is a list
                            if not isinstance(job_skills, list):
                                job_skills = []
                            
                            st.info(f"📊 Job skills extracted: {len(job_skills)} skills")
                            if job_skills:
                                st.info(f"📋 Job skills: {', '.join(job_skills[:5])}{'...' if len(job_skills) > 5 else ''}")
                            
                            for i, score in enumerate(result["detailed_scores"]):
                                # Find matching recommendation
                                matching_recommendation = None
                                for rec in result["recommendations"]:
                                    if rec.get('filename') == score.get('filename'):
                                        matching_recommendation = rec
                                        break
                                
                                # Get skill analysis data with fallback
                                skill_analysis = score.get("skill_analysis", {})
                                if not skill_analysis or not any(skill_analysis.values()):
                                    # Fallback: create skill analysis based on available data
                                    resume_skills = result.get("resume_skills", [])
                                    
                                    # Find skills for this specific resume
                                    resume_skill_data = None
                                    target_filename = score.get('filename', '')
                                    if not target_filename or target_filename == "Unknown":
                                        # Try to get filename from uploaded files
                                        if uploaded_files and i < len(uploaded_files):
                                            target_filename = uploaded_files[i].name
                                    
                                    for rs in resume_skills:
                                        if rs.get('filename') == target_filename:
                                            resume_skill_data = rs
                                            break
                                    
                                    if resume_skill_data and job_skills:
                                        resume_skill_list = resume_skill_data.get('skills', [])
                                        
                                        # Calculate matches using the consistent job skills
                                        matched = list(set(resume_skill_list) & set(job_skills))
                                        missing = list(set(job_skills) - set(resume_skill_list))
                                        extra = list(set(resume_skill_list) - set(job_skills))
                                        
                                        skill_analysis = {
                                            'matched_skills': matched,
                                            'missing_skills': missing,
                                            'extra_skills': extra,
                                            'required_skills': job_skills  # Add required skills for consistency
                                        }
                                    else:
                                        # No fallback data - use empty skill analysis
                                        skill_analysis = {
                                            'matched_skills': [],
                                            'missing_skills': job_skills if job_skills else [],
                                            'extra_skills': [],
                                            'required_skills': job_skills if job_skills else []
                                        }
                                
                                # Get the actual filename from the score or use uploaded file names as fallback
                                filename = score.get("filename", "")
                                if not filename or filename == "Unknown":
                                    # Try to get filename from uploaded files
                                    if uploaded_files and i < len(uploaded_files):
                                        filename = uploaded_files[i].name
                                    else:
                                        filename = f"Resume {i+1}"
                                
                                scoring_result = {
                                    "candidate_name": filename,
                                    "overall_score": score.get("weighted_score", 0),
                                    "skill_score": score.get("score_breakdown", {}).get("skill_match", 0),
                                    "experience_score": score.get("score_breakdown", {}).get("experience_relevance", 0),
                                    "education_score": score.get("score_breakdown", {}).get("section_alignment", 0),
                                    "semantic_score": score.get("score_breakdown", {}).get("semantic_similarity", 0),
                                    "recommendation": score.get("score_category", "Unknown"),
                                    "analysis": matching_recommendation.get("recommendation", "No analysis available") if matching_recommendation else "No analysis available",
                                    "recommendations": matching_recommendation.get("improvement_suggestions", []) if matching_recommendation else [],
                                    "strengths": matching_recommendation.get("strengths", []) if matching_recommendation else [],
                                    "weaknesses": matching_recommendation.get("weaknesses", []) if matching_recommendation else [],
                                    "skill_analysis": skill_analysis  # Use the enhanced skill analysis
                                }
                                scoring_results.append(scoring_result)
                            
                            result["scoring_results"] = scoring_results
                            # Also pass through the detailed_scores for skill analysis
                            result["detailed_scores"] = result["detailed_scores"]
                            st.success(f"✅ Found {len(scoring_results)} real matches!")
                        else:
                            # Debug: Show what's missing
                            if not result.get("detailed_scores"):
                                st.error("❌ No detailed scores found in results. Please check the logs for errors.")
                            if not result.get("recommendations"):
                                st.error("❌ No recommendations found in results. Please check the logs for errors.")
                            
                            # Don't use sample results - show error instead
                            st.error("❌ No real matching results available. Please check the logs and try again.")
                            result["scoring_results"] = []
                        
                        st.session_state["matching_results"] = result
                        st.rerun()
    
    with tab2:
        st.markdown('<h2 class="section-header">Matching Results</h2>', unsafe_allow_html=True)
        
        if "matching_results" in st.session_state:
            results = st.session_state["matching_results"]
            
            # Display top matches
            if "scoring_results" in results and results["scoring_results"]:
                st.subheader("🏆 Top Matches")
                
                for i, match in enumerate(results["scoring_results"][:top_k]):
                    with st.expander(f"#{i+1} - {match.get('candidate_name', 'Unknown')} (Score: {match.get('overall_score', 0)*100:.0f}/100)"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Convert scores to 100-point scale
                            overall_score_100 = match.get('overall_score', 0) * 100
                            semantic_score_100 = match.get('semantic_score', 0) * 100
                            
                            st.metric("Overall Score", f"{overall_score_100:.0f}/100")
                            st.metric("Semantic Similarity", f"{semantic_score_100:.0f}/100")
                        
                        with col2:
                            st.metric("Recommendation", match.get('recommendation', 'N/A'))
                            
                            # Dynamic skill match count
                            skill_analysis = match.get('skill_analysis', {})
                            matched_skills = skill_analysis.get('matched_skills', [])
                            missing_skills = skill_analysis.get('missing_skills', [])
                            extra_skills = skill_analysis.get('extra_skills', [])
                            
                            # Use consistent required skills
                            required_skills = skill_analysis.get('required_skills', [])
                            if not required_skills:
                                required_skills = matched_skills + missing_skills
                            
                            total_required = len(required_skills)
                            total_available = len(matched_skills) + len(extra_skills)
                            overlap_count = len(matched_skills)
                            
                            if total_required > 0:
                                match_percentage = (overlap_count / total_required) * 100
                                st.metric("Skill Match", f"{overlap_count}/{total_required} ({match_percentage:.0f}%)")
                            else:
                                st.metric("Skill Match", "N/A")
                        
                        # Enhanced Skill Analysis Section
                        st.subheader("🔧 Skill Analysis")
                        
                        # Get skill analysis from the scoring results
                        skill_analysis = match.get('skill_analysis', {})
                        
                        if skill_analysis:
                            col3, col4, col5 = st.columns(3)
                            
                            with col3:
                                st.subheader("📋 Skills Available in Resume")
                                available_skills = skill_analysis.get('matched_skills', []) + skill_analysis.get('extra_skills', [])
                                if available_skills:
                                    st.write(f"**Total: {len(available_skills)} skills**")
                                    # Show only first 3 skills as examples
                                    for skill in available_skills[:3]:
                                        st.write(f"• {skill}")
                                    if len(available_skills) > 3:
                                        st.write(f"• ... and {len(available_skills) - 3} more")
                                else:
                                    st.write("• No skills found in resume")
                            
                            with col4:
                                st.subheader("🎯 Skills Required in Job")
                                # Use the consistent required_skills from skill_analysis
                                required_skills = skill_analysis.get('required_skills', [])
                                if not required_skills:
                                    # Fallback to calculated required skills
                                    required_skills = skill_analysis.get('matched_skills', []) + skill_analysis.get('missing_skills', [])
                                
                                if required_skills:
                                    st.write(f"**Total: {len(required_skills)} skills**")
                                    # Show only first 3 skills as examples
                                    for skill in required_skills[:3]:
                                        st.write(f"• {skill}")
                                    if len(required_skills) > 3:
                                        st.write(f"• ... and {len(required_skills) - 3} more")
                                else:
                                    st.write("• No skills specified in job")
                            
                            with col5:
                                st.subheader("✅ Skills Overlap (Matched)")
                                matched_skills = skill_analysis.get('matched_skills', [])
                                if matched_skills:
                                    st.write(f"**Total: {len(matched_skills)} skills**")
                                    # Show only first 3 skills as examples
                                    for skill in matched_skills[:3]:
                                        st.write(f"• {skill}")
                                    if len(matched_skills) > 3:
                                        st.write(f"• ... and {len(matched_skills) - 3} more")
                                else:
                                    st.write("• No skills matched")
                        else:
                            st.info("Skill analysis not available for this candidate")
                        
                        # Key Points from Resume
                        st.subheader("📋 Key Points from Resume")
                        
                        # Extract key points from the resume data
                        key_points = []
                        if "parsed_resumes" in results:
                            for resume in results["parsed_resumes"]:
                                # Match by filename or candidate name
                                if (resume.get('filename') == match.get('candidate_name') or 
                                    resume.get('filename') == match.get('candidate_name').replace('.pdf', '')):
                                    # Extract key points from different sections
                                    sections = resume.get('sections', {})
                                    
                                    # Get experience highlights
                                    experience_text = sections.get('experience', '')
                                    if experience_text:
                                        # Extract first experience point
                                        lines = experience_text.split('\n')
                                        for line in lines:
                                            if line.strip() and len(line.strip()) > 20:
                                                key_points.append(f"💼 {line.strip()[:100]}...")
                                                break
                                    
                                    # Get education highlights
                                    education_text = sections.get('education', '')
                                    if education_text:
                                        lines = education_text.split('\n')
                                        for line in lines:
                                            if line.strip() and len(line.strip()) > 20:
                                                key_points.append(f"🎓 {line.strip()[:100]}...")
                                                break
                                    
                                    # Get skills highlights
                                    skills_text = sections.get('skills', '')
                                    if skills_text:
                                        skills_list = skills_text.split(',')[:3]  # Top 3 skills
                                        if skills_list:
                                            key_points.append(f"🔧 Skills: {', '.join(skills_list)}")
                                    
                                    break
                        
                        if key_points:
                            for point in key_points[:2]:  # Show 2 key points
                                st.write(point)
                        else:
                            st.write("• Key points not available")
                        
                        # Removed detailed analysis, strengths, weaknesses, and recommendations sections
            else:
                st.info("No matching results available. Please run the matching process first.")
        else:
            st.info("No results available. Please upload resumes and run the matching process.")
    
    with tab3:
        st.markdown('<h2 class="section-header">Detailed Analysis</h2>', unsafe_allow_html=True)
        
        if "matching_results" in st.session_state:
            results = st.session_state["matching_results"]
            

            # Visualizations
            if "scoring_results" in results and results["scoring_results"]:
                st.subheader("📊 Score Distribution")
                
                # Create score distribution chart
                # Convert the scoring results to the format expected by plot_matching_scores
                score_data = []
                for i, match in enumerate(results["scoring_results"]):
                    score_data.append({
                        'filename': match.get('candidate_name', f'Candidate {i+1}'),
                        'similarity_score': match.get('overall_score', 0)
                    })
                
                fig = visualizer.plot_matching_scores(score_data, top_k=len(score_data))
                st.plotly_chart(fig, use_container_width=True)
                
                # Skill gap analysis
                if "job_skills" in results and results["job_skills"]:
                    st.subheader("🎯 Skill Gap Analysis")
                    
                    # This would be enhanced with actual skill gap data
                    st.info("Skill gap analysis would show missing skills for each candidate.")
        else:
            st.info("No analysis data available. Please run the matching process first.")
    
    with tab4:
        st.markdown('<h2 class="section-header">Workflow Visualization</h2>', unsafe_allow_html=True)
        
        # Create workflow graph
        st.subheader("🔄 LangGraph Workflow")
        
        # Create a simple workflow visualization
        G = nx.DiGraph()
        
        # Add nodes
        nodes = [
            "Parse Resumes", "Extract Skills", "Generate Embeddings",
            "Store in ChromaDB", "Search & Match", "Score & Rank"
        ]
        
        for node in nodes:
            G.add_node(node)
        
        # Add edges
        edges = [
            ("Parse Resumes", "Extract Skills"),
            ("Extract Skills", "Generate Embeddings"),
            ("Generate Embeddings", "Store in ChromaDB"),
            ("Store in ChromaDB", "Search & Match"),
            ("Search & Match", "Score & Rank")
        ]
        
        for edge in edges:
            G.add_edge(edge[0], edge[1])
        
        # Create the visualization
        fig = visualizer.plot_workflow_graph(G)
        st.plotly_chart(fig, use_container_width=True)
        
        # Workflow status
        if "matching_results" in st.session_state:
            results = st.session_state["matching_results"]
            
            st.subheader("📈 Processing Statistics")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Resumes Processed", len(results.get("parsed_resumes", [])))
            
            with col2:
                st.metric("Skills Extracted", len(results.get("job_skills", [])))
            
            with col3:
                st.metric("Matches Found", len(results.get("scoring_results", [])))
            
            # Processing timeline
            if "workflow_status" in results:
                 st.subheader("⏱️ Processing Timeline")
                 
                 timeline_data = results["workflow_status"]
                 
                 # Handle different data types for workflow_status
                 if isinstance(timeline_data, dict):
                     for step, status in timeline_data.items():
                         if isinstance(status, dict) and status.get("completed"):
                             st.success(f"✅ {step}: {status.get('duration', 'N/A')}")
                         else:
                             st.info(f"⏳ {step}: Pending")
                 elif isinstance(timeline_data, str):
                     st.info(f"📊 Workflow Status: {timeline_data}")
                 else:
                     st.info("📊 Workflow processing completed")
    
    with tab5:
        create_enhanced_tab5()
        # st.markdown('<h2 class="section-header">Resume Builder</h2>', unsafe_allow_html=True)
        
        # # Resume builder mode selection
        # builder_mode = st.radio(
        #     "Choose your resume building mode:",
        #     ["Create New Resume", "Load Template", "Import from JSON"]
        # )
        
        # if builder_mode == "Create New Resume":
        #     # Create the resume form
        #     resume_data = resume_builder.create_resume_form()
            
        #     # Preview and generate buttons
        #     col1, col2, col3 = st.columns(3)
            
        #     with col1:
        #         if st.button("👁️ Preview Resume", type="primary"):
        #             if resume_data.get('name') and resume_data.get('email'):
        #                 resume_builder.preview_resume(resume_data)
        #             else:
        #                 st.error("Please fill in at least your name and email to preview.")
            
        #     with col2:
        #         if st.button("📄 Generate PDF", type="primary"):
        #             if resume_data.get('name') and resume_data.get('email'):
        #                 try:
        #                     pdf_content = resume_builder.generate_pdf(resume_data)
        #                     filename = f"{resume_data['name'].replace(' ', '_')}_resume.pdf"
                            
        #                     # Create download link
        #                     download_link = resume_builder.get_pdf_download_link(pdf_content, filename)
        #                     st.markdown(download_link, unsafe_allow_html=True)
                            
        #                     st.success(f"✅ PDF generated successfully! Click the link above to download.")
        #                 except Exception as e:
        #                     st.error(f"❌ Error generating PDF: {str(e)}")
        #             else:
        #                 st.error("Please fill in at least your name and email to generate PDF.")
            
        #     with col3:
        #         if st.button("💾 Save as JSON"):
        #             if resume_data.get('name'):
        #                 # Convert dates to strings for JSON serialization
        #                 json_data = resume_data.copy()
        #                 for exp in json_data.get('experience', []):
        #                     if exp.get('start_date'):
        #                         exp['start_date'] = exp['start_date'].isoformat()
        #                     if exp.get('end_date'):
        #                         exp['end_date'] = exp['end_date'].isoformat()
                        
        #                 for edu in json_data.get('education', []):
        #                     if edu.get('graduation_date'):
        #                         edu['graduation_date'] = edu['graduation_date'].isoformat()
                        
        #                 # Create download link for JSON
        #                 json_str = json.dumps(json_data, indent=2)
        #                 b64 = base64.b64encode(json_str.encode()).decode()
        #                 href = f'<a href="data:file/json;base64,{b64}" download="{resume_data["name"].replace(" ", "_")}_resume.json">Download JSON</a>'
        #                 st.markdown(href, unsafe_allow_html=True)
        #                 st.success("✅ JSON file ready for download!")
        
        # elif builder_mode == "Load Template":
        #     st.subheader("📋 Resume Templates")
            
        #     template_option = st.selectbox(
        #         "Choose a template:",
        #         ["Software Engineer", "Data Scientist", "Product Manager", "Marketing Specialist", "Custom"]
        #     )
            
        #     if template_option != "Custom":
        #         # Load template data
        #         template_data = resume_builder.load_template(template_option)
        #         if template_data:
        #             st.success(f"✅ Loaded {template_option} template!")
                    
        #             # Show template preview
        #             with st.expander("Template Preview", expanded=True):
        #                 resume_builder.preview_resume(template_data)
                    
        #             # Allow editing
        #             if st.button("✏️ Edit Template"):
        #                 st.session_state['template_data'] = template_data
        #                 st.rerun()
        
        # else:  # Import from JSON
        #     st.subheader("📁 Import Resume from JSON")
            
        #     uploaded_json = st.file_uploader(
        #         "Upload JSON file",
        #         type=['json'],
        #         help="Upload a previously saved resume JSON file"
        #     )
            
        #     if uploaded_json:
        #         try:
        #             json_content = uploaded_json.read()
        #             resume_data = json.loads(json_content.decode('utf-8'))
                    
        #             # Convert date strings back to date objects
        #             for exp in resume_data.get('experience', []):
        #                 if exp.get('start_date'):
        #                     exp['start_date'] = datetime.fromisoformat(exp['start_date']).date()
        #                 if exp.get('end_date'):
        #                     exp['end_date'] = datetime.fromisoformat(exp['end_date']).date()
                    
        #             for edu in resume_data.get('education', []):
        #                 if edu.get('graduation_date'):
        #                     edu['graduation_date'] = datetime.fromisoformat(edu['graduation_date']).date()
                    
        #             st.success("✅ JSON file loaded successfully!")
                    
        #             # Show preview
        #             resume_builder.preview_resume(resume_data)
                    
        #             # Generate PDF option
        #             if st.button("📄 Generate PDF from Imported Data", type="primary"):
        #                 try:
        #                     pdf_content = resume_builder.generate_pdf(resume_data)
        #                     filename = f"{resume_data.get('name', 'resume')}_resume.pdf"
                            
        #                     download_link = resume_builder.get_pdf_download_link(pdf_content, filename)
        #                     st.markdown(download_link, unsafe_allow_html=True)
                            
        #                     st.success(f"✅ PDF generated successfully!")
        #                 except Exception as e:
        #                     st.error(f"❌ Error generating PDF: {str(e)}")
                
        #         except Exception as e:
        #             st.error(f"❌ Error loading JSON file: {str(e)}")

if __name__ == "__main__":
    try:
        # Clean up old log files (keep last 30 days)
        cleanup_old_logs("logs", 30)
        logger.info("🧹 Old log files cleaned up")
        
        # Run the main application
        main()
        
        logger.info("✅ Application completed successfully")
    except Exception as e:
        logger.error(f"❌ Application failed: {str(e)}")
        raise
