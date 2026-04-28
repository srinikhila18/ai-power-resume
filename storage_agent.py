"""
Storage Agent for Chroma DB operations
"""
from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
import chromadb
import logging
from config.settings import COLLECTION_NAME, EMBEDDING_DIMENSION

logger = logging.getLogger(__name__)

class StorageAgent:
    """Agent responsible for Chroma DB storage operations"""
    
    def __init__(self):
        self.collection_name = COLLECTION_NAME
        self.embedding_dimension = EMBEDDING_DIMENSION
        
        # Initialize Chroma DB client (in-memory to avoid conflicts)
        self.client = chromadb.Client()
        
        logger.info(f"Initialized in-memory Chroma DB client")
    
    def initialize_collection(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initialize or get existing Chroma DB collection
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with collection information
        """
        try:
            # Check if collection exists
            try:
                collection = self.client.get_collection(name=self.collection_name)
                logger.info(f"Using existing collection: {self.collection_name}")
            except:
                # Create new collection
                collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "Resume embeddings for job matching"}
                )
                logger.info(f"Created new collection: {self.collection_name}")
            
            # Get collection info
            collection_info = {
                'name': collection.name,
                'count': collection.count(),
                'metadata': collection.metadata
            }
            
            logger.info(f"Collection initialized. Current count: {collection_info['count']}")
            
            return {
                **state,
                'collection': collection,
                'collection_info': collection_info,
                'storage_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error initializing collection: {str(e)}")
            return {
                **state,
                'collection': None,
                'collection_info': {},
                'storage_errors': [f"Collection initialization failed: {str(e)}"]
            }
    
    def store_resume_embeddings(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store resume embeddings in Chroma DB
        
        Args:
            state: Current workflow state containing resume embeddings
            
        Returns:
            Updated state with storage results
        """
        import time
        start_time = time.time()
        
        logger.info("💾 STAGE 4: Starting Resume Embedding Storage")
        logger.info("=" * 50)
        
        try:
            collection = state.get('collection')
            resume_embeddings = state.get('resume_embeddings', [])
            
            logger.info(f"📊 Found {len(resume_embeddings)} resume embeddings to store")
            
            if not collection:
                logger.error("❌ No collection available for storage")
                return {
                    **state,
                    'storage_errors': ['No collection available for storage'],
                    'logs': state.get('logs', []) + [f"❌ Storage: No collection available"]
                }
            
            if not resume_embeddings:
                logger.warning("❌ No resume embeddings to store")
                return {
                    **state,
                    'stored_resumes': [],
                    'storage_errors': ['No resume embeddings to store'],
                    'logs': state.get('logs', []) + [f"❌ Storage: No resume embeddings to store"]
                }
            
            logger.info(f"🔄 Starting to store {len(resume_embeddings)} resume embeddings...")
            
            stored_resumes = []
            storage_errors = []
            
            for i, resume_embedding in enumerate(resume_embeddings):
                try:
                    filename = resume_embedding.get('filename', 'Unknown')
                    full_text_embedding = resume_embedding.get('full_text_embedding', [])
                    
                    logger.info(f"💾 Storing resume {i+1}/{len(resume_embeddings)}: {filename}")
                    logger.info(f"   - Embedding dimensions: {len(full_text_embedding)}")
                    
                    if not full_text_embedding:
                        error_msg = f"No embedding available for {filename}"
                        storage_errors.append(error_msg)
                        logger.error(f"❌ {error_msg}")
                        continue
                    
                    # Prepare metadata
                    logger.info(f"📋 Preparing metadata for {filename}...")
                    metadata = {
                        'filename': filename,
                        'embedding_type': 'resume',
                        'sections': ', '.join(list(resume_embedding.get('section_embeddings', {}).keys()))  # Convert list to string
                    }
                    
                    # Add section embeddings to metadata
                    section_embeddings = resume_embedding.get('section_embeddings', {})
                    for section_name, section_embedding in section_embeddings.items():
                        if section_embedding:
                            metadata[f'{section_name}_embedding'] = str(section_embedding[:10])  # Store first 10 values as string
                    
                    logger.info(f"   - Metadata keys: {list(metadata.keys())}")
                    
                    # Store in Chroma DB
                    logger.info(f"🔄 Adding to ChromaDB collection...")
                    collection.add(
                        embeddings=[full_text_embedding],
                        documents=[f"Resume: {filename}"],
                        metadatas=[metadata],
                        ids=[f"resume_{filename.replace('.pdf', '').replace(' ', '_')}"]
                    )
                    
                    stored_resumes.append({
                        'filename': filename,
                        'id': f"resume_{filename.replace('.pdf', '').replace(' ', '_')}",
                        'embedding_dimension': len(full_text_embedding)
                    })
                    
                    logger.info(f"✅ Successfully stored embedding for {filename}")
                    
                except Exception as e:
                    error_msg = f"Error storing embedding for {resume_embedding.get('filename', 'Unknown')}: {str(e)}"
                    storage_errors.append(error_msg)
                    logger.error(f"❌ {error_msg}")
            
            # Update collection info
            collection_info = {
                'name': collection.name,
                'count': collection.count(),
                'metadata': collection.metadata
            }
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 Resume Storage Summary:")
            logger.info(f"   - Total embeddings: {len(resume_embeddings)}")
            logger.info(f"   - Successfully stored: {len(stored_resumes)}")
            logger.info(f"   - Errors: {len(storage_errors)}")
            logger.info(f"   - Collection count: {collection_info['count']}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ Storage: {len(stored_resumes)}/{len(resume_embeddings)} embeddings stored in {duration:.2f}s")
            
            return {
                **state,
                'stored_resumes': stored_resumes,
                'storage_errors': storage_errors,
                'collection_info': collection_info,
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"Error in resume embedding storage: {str(e)}")
            return {
                **state,
                'stored_resumes': [],
                'storage_errors': [f"Resume embedding storage failed: {str(e)}"]
            }
    
    def store_job_embedding(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store job embedding in Chroma DB for future reference
        
        Args:
            state: Current workflow state containing job embeddings
            
        Returns:
            Updated state with job storage results
        """
        try:
            collection = state.get('collection')
            job_embeddings = state.get('job_embeddings', {})
            job_description = state.get('job_description', '')
            
            if not collection:
                logger.error("No collection available for job storage")
                return {
                    **state,
                    'job_storage_errors': ['No collection available for job storage']
                }
            
            if not job_embeddings:
                logger.warning("No job embeddings to store")
                return {
                    **state,
                    'stored_job': None,
                    'job_storage_errors': ['No job embeddings to store']
                }
            
            logger.info("Starting to store job embedding")
            
            # Get job embeddings
            full_description_embedding = job_embeddings.get('full_description', [])
            skills_embedding = job_embeddings.get('skills', [])
            
            if not full_description_embedding:
                logger.error("No job description embedding available")
                return {
                    **state,
                    'stored_job': None,
                    'job_storage_errors': ['No job description embedding available']
                }
            
            # Prepare metadata
            metadata = {
                'embedding_type': 'job_description',
                'description_length': len(job_description),
                'has_skills_embedding': bool(skills_embedding)
            }
            
            # Add skills embedding to metadata if available
            if skills_embedding:
                metadata['skills_embedding'] = str(skills_embedding[:10])
            
            # Store in Chroma DB
            job_id = f"job_{hash(job_description) % 1000000}"  # Simple hash-based ID
            
            collection.add(
                embeddings=[full_description_embedding],
                documents=[f"Job Description: {job_description[:100]}..."],
                metadatas=[metadata],
                ids=[job_id]
            )
            
            stored_job = {
                'id': job_id,
                'embedding_dimension': len(full_description_embedding),
                'has_skills_embedding': bool(skills_embedding)
            }
            
            logger.info(f"Job embedding stored with ID: {job_id}")
            
            return {
                **state,
                'stored_job': stored_job,
                'job_storage_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error in job embedding storage: {str(e)}")
            return {
                **state,
                'stored_job': None,
                'job_storage_errors': [f"Job embedding storage failed: {str(e)}"]
            }
    
    def clear_collection(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clear the collection (useful for testing or resetting)
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with clear results
        """
        try:
            collection = state.get('collection')
            
            if not collection:
                logger.warning("No collection to clear")
                return {
                    **state,
                    'clear_errors': ['No collection to clear']
                }
            
            # Delete collection
            self.client.delete_collection(name=self.collection_name)
            
            # Recreate collection
            collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Resume embeddings for job matching"}
            )
            
            logger.info(f"Collection {self.collection_name} cleared and recreated")
            
            return {
                **state,
                'collection': collection,
                'collection_info': {
                    'name': collection.name,
                    'count': 0,
                    'metadata': collection.metadata
                },
                'clear_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return {
                **state,
                'clear_errors': [f"Collection clear failed: {str(e)}"]
            }
    
    def validate_storage(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate storage operations
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with validation results
        """
        stored_resumes = state.get('stored_resumes', [])
        stored_job = state.get('stored_job')
        collection_info = state.get('collection_info', {})
        
        # Check if resumes were stored
        if not stored_resumes:
            logger.error("No resumes stored in database")
            return {
                **state,
                'workflow_status': 'failed',
                'error_message': 'No resumes stored in database'
            }
        
        # Check collection count
        expected_count = len(stored_resumes)
        if stored_job:
            expected_count += 1
        
        actual_count = collection_info.get('count', 0)
        
        if actual_count < expected_count:
            logger.warning(f"Storage validation warning. Expected {expected_count}, got {actual_count}")
            return {
                **state,
                'workflow_status': 'warning',
                'warning_message': f'Storage incomplete. Expected {expected_count}, got {actual_count}'
            }
        
        logger.info(f"Storage validation passed. {actual_count} items in collection")
        
        return {
            **state,
            'workflow_status': 'success',
            'next_step': 'semantic_search',
            'total_stored_items': actual_count
        }
    
    def get_initialization_node(self):
        """Get the collection initialization node for LangGraph"""
        return self.initialize_collection
    
    def get_resume_storage_node(self):
        """Get the resume storage node for LangGraph"""
        return self.store_resume_embeddings
    
    def get_job_storage_node(self):
        """Get the job storage node for LangGraph"""
        return self.store_job_embedding
    
    def get_clear_node(self):
        """Get the collection clear node for LangGraph"""
        return self.clear_collection
    
    def get_validation_node(self):
        """Get the validation node for LangGraph"""
        return self.validate_storage
