"""
Embedding Agent for generating Gemini embeddings
"""
from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
from utils.embedding_utils import EmbeddingGenerator, VectorOperations
import logging

logger = logging.getLogger(__name__)

class EmbeddingAgent:
    """Agent responsible for generating embeddings using Gemini API"""
    
    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.vector_ops = VectorOperations()
    
    def generate_resume_embeddings(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate embeddings for parsed resumes
        
        Args:
            state: Current workflow state containing parsed resumes
            
        Returns:
            Updated state with resume embeddings
        """
        import time
        start_time = time.time()
        
        logger.info("🧠 STAGE 3: Starting Resume Embedding Generation")
        logger.info("=" * 50)
        
        try:
            parsed_resumes = state.get('parsed_resumes', [])
            
            logger.info(f"📄 Found {len(parsed_resumes)} parsed resumes")
            
            if not parsed_resumes:
                logger.warning("❌ No parsed resumes for embedding generation")
                return {
                    **state,
                    'resume_embeddings': [],
                    'embedding_errors': ['No parsed resumes available'],
                    'logs': state.get('logs', []) + [f"❌ Resume Embeddings: No parsed resumes available"]
                }
            
            logger.info(f"🔄 Starting embedding generation for {len(parsed_resumes)} resumes...")
            
            resume_embeddings = []
            embedding_errors = []
            
            for i, resume in enumerate(parsed_resumes):
                try:
                    filename = resume.get('filename', 'Unknown')
                    resume_text = resume.get('text', '')
                    
                    logger.info(f"📄 Processing resume {i+1}/{len(parsed_resumes)}: {filename}")
                    logger.info(f"   - Text length: {len(resume_text)} characters")
                    
                    # Generate embeddings for different sections
                    logger.info(f"🔄 Generating embeddings for {filename}...")
                    embeddings = self.embedding_generator.generate_resume_embeddings(resume)
                    
                    # Log embedding details
                    full_text_embedding = embeddings.get('full_text', [])
                    section_embeddings = {k: v for k, v in embeddings.items() if k != 'full_text'}
                    
                    logger.info(f"✅ Generated embeddings for {filename}")
                    logger.info(f"   - Full text embedding: {len(full_text_embedding)} dimensions")
                    logger.info(f"   - Section embeddings: {list(section_embeddings.keys())}")
                    
                    resume_embeddings.append({
                        'filename': filename,
                        'embeddings': embeddings,
                        'full_text_embedding': full_text_embedding,
                        'section_embeddings': section_embeddings
                    })
                    
                except Exception as e:
                    error_msg = f"Error generating embeddings for {resume.get('filename', 'Unknown')}: {str(e)}"
                    embedding_errors.append(error_msg)
                    logger.error(f"❌ {error_msg}")
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 Resume Embedding Generation Summary:")
            logger.info(f"   - Total resumes: {len(parsed_resumes)}")
            logger.info(f"   - Successful: {len(resume_embeddings)}")
            logger.info(f"   - Failed: {len(embedding_errors)}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ Resume Embeddings: {len(resume_embeddings)}/{len(parsed_resumes)} embeddings generated in {duration:.2f}s")
            
            return {
                **state,
                'resume_embeddings': resume_embeddings,
                'embedding_errors': embedding_errors,
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"Error in resume embedding generation: {str(e)}")
            return {
                **state,
                'resume_embeddings': [],
                'embedding_errors': [f"Resume embedding generation failed: {str(e)}"]
            }
    
    def generate_job_embeddings(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate embeddings for job description and extracted skills
        
        Args:
            state: Current workflow state containing job requirements
            
        Returns:
            Updated state with job embeddings
        """
        import time
        start_time = time.time()
        
        logger.info("🧠 STAGE 3.5: Starting Job Embedding Generation")
        logger.info("=" * 50)
        
        try:
            job_description = state.get('job_description', '')
            job_requirements = state.get('job_requirements', {})
            
            logger.info(f"📝 Job description length: {len(job_description)} characters")
            logger.info(f"📊 Job requirements keys: {list(job_requirements.keys()) if job_requirements else 'None'}")
            
            if not job_description.strip():
                logger.warning("❌ No job description for embedding generation")
                return {
                    **state,
                    'job_embeddings': {},
                    'job_embedding_errors': ['No job description provided'],
                    'logs': state.get('logs', []) + [f"❌ Job Embeddings: No job description provided"]
                }
            
            logger.info("🔄 Starting job embedding generation...")
            
            # Extract skills for embedding
            extracted_skills = job_requirements.get('skills', [])
            logger.info(f"📋 Extracted skills count: {len(extracted_skills)}")
            
            if extracted_skills:
                logger.info(f"📋 Sample skills: {', '.join(extracted_skills[:5])}")
            
            # Generate embeddings
            logger.info("🔄 Calling embedding generator...")
            job_embeddings = self.embedding_generator.generate_job_embedding(
                job_description, 
                extracted_skills
            )
            
            logger.info("✅ Job embedding generation completed")
            logger.info(f"📊 Job embeddings keys: {list(job_embeddings.keys()) if job_embeddings else 'None'}")
            
            # Log embedding details
            if job_embeddings:
                for key, embedding in job_embeddings.items():
                    if embedding:
                        logger.info(f"   - {key}: {len(embedding)} dimensions")
                    else:
                        logger.warning(f"   - {key}: No embedding generated")
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 Job Embedding Generation Summary:")
            logger.info(f"   - Job description: {len(job_description)} chars")
            logger.info(f"   - Skills extracted: {len(extracted_skills)}")
            logger.info(f"   - Embeddings generated: {len(job_embeddings) if job_embeddings else 0}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ Job Embeddings: {len(job_embeddings) if job_embeddings else 0} embeddings generated in {duration:.2f}s")
            
            return {
                **state,
                'job_embeddings': job_embeddings,
                'job_embedding_errors': [],
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"❌ Error in job embedding generation: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                **state,
                'job_embeddings': {},
                'job_embedding_errors': [f"Job embedding generation failed: {str(e)}"],
                'logs': state.get('logs', []) + [f"❌ Job Embeddings: {str(e)}"]
            }
    
    def create_combined_embeddings(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create combined embeddings for better matching
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with combined embeddings
        """
        try:
            resume_embeddings = state.get('resume_embeddings', [])
            job_embeddings = state.get('job_embeddings', {})
            
            if not resume_embeddings or not job_embeddings:
                logger.warning("Missing embeddings for combination")
                return {
                    **state,
                    'combined_embeddings': [],
                    'combination_errors': ['Missing embeddings for combination']
                }
            
            logger.info("Creating combined embeddings for enhanced matching")
            
            combined_embeddings = []
            
            for resume_embedding in resume_embeddings:
                try:
                    # Get resume embeddings
                    full_text_embedding = resume_embedding.get('full_text_embedding', [])
                    section_embeddings = resume_embedding.get('section_embeddings', {})
                    
                    # Get job embeddings
                    job_full_embedding = job_embeddings.get('full_description', [])
                    job_skills_embedding = job_embeddings.get('skills', [])
                    
                    # Create weighted combination of embeddings
                    resume_embeddings_list = [full_text_embedding]
                    resume_weights = [0.6]  # Full text gets highest weight
                    
                    # Add section embeddings with lower weights
                    for section_name, section_embedding in section_embeddings.items():
                        if section_embedding:
                            resume_embeddings_list.append(section_embedding)
                            # Different weights for different sections
                            if section_name == 'skills':
                                resume_weights.append(0.3)
                            elif section_name == 'experience':
                                resume_weights.append(0.2)
                            else:
                                resume_weights.append(0.1)
                    
                    # Create combined resume embedding
                    combined_resume_embedding = self.vector_ops.weighted_average_embeddings(
                        resume_embeddings_list, 
                        resume_weights
                    )
                    
                    # Create combined job embedding
                    job_embeddings_list = [job_full_embedding]
                    job_weights = [0.7]  # Full description gets highest weight
                    
                    if job_skills_embedding:
                        job_embeddings_list.append(job_skills_embedding)
                        job_weights.append(0.3)
                    
                    combined_job_embedding = self.vector_ops.weighted_average_embeddings(
                        job_embeddings_list, 
                        job_weights
                    )
                    
                    combined_embeddings.append({
                        'filename': resume_embedding.get('filename', 'Unknown'),
                        'resume_embedding': combined_resume_embedding,
                        'job_embedding': combined_job_embedding,
                        'section_embeddings': section_embeddings,
                        'full_text_embedding': full_text_embedding
                    })
                    
                except Exception as e:
                    logger.error(f"Error creating combined embedding for {resume_embedding.get('filename', 'Unknown')}: {str(e)}")
                    continue
            
            logger.info(f"Combined embeddings created for {len(combined_embeddings)} resumes")
            
            return {
                **state,
                'combined_embeddings': combined_embeddings,
                'combination_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error in combined embedding creation: {str(e)}")
            return {
                **state,
                'combined_embeddings': [],
                'combination_errors': [f"Combined embedding creation failed: {str(e)}"]
            }
    
    def validate_embeddings(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate generated embeddings
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with validation results
        """
        resume_embeddings = state.get('resume_embeddings', [])
        job_embeddings = state.get('job_embeddings', {})
        combined_embeddings = state.get('combined_embeddings', [])
        
        # Check resume embeddings
        if not resume_embeddings:
            logger.error("No resume embeddings generated")
            return {
                **state,
                'workflow_status': 'failed',
                'error_message': 'No resume embeddings generated'
            }
        
        # Check job embeddings
        if not job_embeddings:
            logger.error("No job embeddings generated")
            return {
                **state,
                'workflow_status': 'failed',
                'error_message': 'No job embeddings generated'
            }
        
        # Check combined embeddings
        if not combined_embeddings:
            logger.warning("No combined embeddings created")
            return {
                **state,
                'workflow_status': 'warning',
                'warning_message': 'No combined embeddings created'
            }
        
        # Validate embedding dimensions
        try:
            embedding_dimension = self.embedding_generator.get_embedding_dimension()
            logger.info(f"Embedding dimension: {embedding_dimension}")
            
            # Check if all embeddings have the same dimension
            for resume_embedding in resume_embeddings:
                full_text_embedding = resume_embedding.get('full_text_embedding', [])
                if full_text_embedding and len(full_text_embedding) != embedding_dimension:
                    logger.warning(f"Embedding dimension mismatch for {resume_embedding.get('filename', 'Unknown')}")
            
        except Exception as e:
            logger.warning(f"Could not validate embedding dimensions: {str(e)}")
        
        logger.info(f"Embedding validation passed. {len(resume_embeddings)} resume embeddings, {len(combined_embeddings)} combined embeddings")
        
        return {
            **state,
            'workflow_status': 'success',
            'next_step': 'vector_storage',
            'embedding_dimension': embedding_dimension if 'embedding_dimension' in locals() else None
        }
    
    def get_resume_embeddings_node(self):
        """Get the resume embeddings generation node for LangGraph"""
        return self.generate_resume_embeddings
    
    def get_job_embeddings_node(self):
        """Get the job embeddings generation node for LangGraph"""
        return self.generate_job_embeddings
    
    def get_combined_embeddings_node(self):
        """Get the combined embeddings creation node for LangGraph"""
        return self.create_combined_embeddings
    
    def get_validation_node(self):
        """Get the validation node for LangGraph"""
        return self.validate_embeddings
