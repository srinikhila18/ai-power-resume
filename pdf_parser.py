"""
PDF Parsing Agent for LangGraph workflow
"""
from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
from utils.pdf_utils import PDFProcessor
import logging

logger = logging.getLogger(__name__)

class PDFParserAgent:
    """Agent responsible for parsing PDF resumes"""
    
    def __init__(self):
        self.pdf_processor = PDFProcessor()
    
    def parse_resumes(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse uploaded PDF resumes and extract text and sections
        
        Args:
            state: Current workflow state containing uploaded files
            
        Returns:
            Updated state with parsed resume data
        """
        import time
        start_time = time.time()
        
        logger.info("🔍 STAGE 1: Starting PDF Resume Parsing")
        logger.info("=" * 50)
        
        try:
            uploaded_files = state.get('uploaded_files', [])
            
            logger.info(f"📁 Found {len(uploaded_files)} uploaded files")
            
            if not uploaded_files:
                logger.warning("❌ No files uploaded for parsing")
                return {
                    **state,
                    'parsed_resumes': [],
                    'parsing_errors': ['No files uploaded'],
                    'logs': state.get('logs', []) + [f"❌ PDF Parsing: No files uploaded"]
                }
            
            # Log file details
            for i, file in enumerate(uploaded_files):
                logger.info(f"📄 File {i+1}: {file.name} ({file.size} bytes)")
            
            logger.info(f"🔄 Starting to parse {len(uploaded_files)} PDF files...")
            
            # Process files in batch
            logger.info("📋 Preparing files for batch processing...")
            files_data = [(file.name, file.read()) for file in uploaded_files]
            logger.info(f"✅ Prepared {len(files_data)} files for processing")
            
            logger.info("🔄 Calling PDF processor...")
            parsing_results = self.pdf_processor.process_batch_pdfs(files_data)
            logger.info(f"✅ PDF processor returned {len(parsing_results)} results")
            
            # Separate successful and failed parses
            successful_parses = []
            parsing_errors = []
            
            logger.info("📊 Analyzing parsing results...")
            for i, result in enumerate(parsing_results):
                if result['success']:
                    successful_parses.append(result)
                    logger.info(f"✅ Successfully parsed: {result['filename']}")
                    logger.info(f"   - Text length: {len(result.get('text', ''))} chars")
                    logger.info(f"   - Sections found: {list(result.get('sections', {}).keys())}")
                else:
                    parsing_errors.append(f"{result['filename']}: {result['error']}")
                    logger.error(f"❌ Failed to parse {result['filename']}: {result['error']}")
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 PDF Parsing Summary:")
            logger.info(f"   - Total files: {len(uploaded_files)}")
            logger.info(f"   - Successful: {len(successful_parses)}")
            logger.info(f"   - Failed: {len(parsing_errors)}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ PDF Parsing: {len(successful_parses)}/{len(uploaded_files)} files parsed successfully in {duration:.2f}s")
            
            return {
                **state,
                'parsed_resumes': successful_parses,
                'parsing_errors': parsing_errors,
                'total_resumes': len(successful_parses),
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"Error in PDF parsing agent: {str(e)}")
            return {
                **state,
                'parsed_resumes': [],
                'parsing_errors': [f"PDF parsing failed: {str(e)}"]
            }
    
    def validate_parsing_results(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate parsing results and determine next steps
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with validation results
        """
        parsed_resumes = state.get('parsed_resumes', [])
        parsing_errors = state.get('parsing_errors', [])
        
        # Check if we have any successfully parsed resumes
        if not parsed_resumes:
            logger.error("No resumes successfully parsed")
            return {
                **state,
                'workflow_status': 'failed',
                'error_message': 'No resumes could be parsed successfully'
            }
        
        # Check if we have too many errors
        error_threshold = 0.5  # 50% error rate
        total_files = len(parsed_resumes) + len(parsing_errors)
        error_rate = len(parsing_errors) / total_files if total_files > 0 else 0
        
        if error_rate > error_threshold:
            logger.warning(f"High error rate in parsing: {error_rate:.2%}")
            return {
                **state,
                'workflow_status': 'warning',
                'warning_message': f'High parsing error rate: {error_rate:.2%}'
            }
        
        logger.info(f"Parsing validation passed. {len(parsed_resumes)} resumes ready for processing")
        return {
            **state,
            'workflow_status': 'success',
            'next_step': 'ner_extraction'
        }
    
    def get_agent_node(self):
        """Get the agent node for LangGraph"""
        return self.parse_resumes
    
    def get_validation_node(self):
        """Get the validation node for LangGraph"""
        return self.validate_parsing_results
