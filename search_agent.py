"""
Search Agent for semantic similarity search and ranking
"""
from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
from utils.embedding_utils import EmbeddingGenerator
import logging
from config.settings import TOP_K_RESULTS, SIMILARITY_THRESHOLD, MIN_MATCH_SCORE

logger = logging.getLogger(__name__)

class SearchAgent:
    """Agent responsible for semantic similarity search and ranking"""
    
    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.top_k = TOP_K_RESULTS
        self.similarity_threshold = SIMILARITY_THRESHOLD
        self.min_match_score = MIN_MATCH_SCORE
    
    def perform_semantic_search(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform semantic similarity search using Chroma DB
        
        Args:
            state: Current workflow state containing job embeddings and collection
            
        Returns:
            Updated state with search results
        """
        import time
        start_time = time.time()
        
        logger.info("🔍 STAGE 5: Starting Semantic Search")
        logger.info("=" * 50)
        
        try:
            collection = state.get('collection')
            job_embeddings = state.get('job_embeddings', {})
            
            logger.info(f"📊 Collection available: {collection is not None}")
            logger.info(f"📊 Job embeddings available: {len(job_embeddings) if job_embeddings else 0} keys")
            
            if not collection:
                logger.error("❌ No collection available for search")
                return {
                    **state,
                    'search_errors': ['No collection available for search'],
                    'logs': state.get('logs', []) + [f"❌ Search: No collection available"]
                }
            
            if not job_embeddings:
                logger.error("❌ No job embeddings available for search")
                return {
                    **state,
                    'search_errors': ['No job embeddings available for search'],
                    'logs': state.get('logs', []) + [f"❌ Search: No job embeddings available"]
                }
            
            # Get job embedding for search
            job_embedding = job_embeddings.get('full_description', [])
            logger.info(f"📊 Job embedding dimensions: {len(job_embedding) if job_embedding else 0}")
            
            if not job_embedding:
                logger.error("❌ No job description embedding available for search")
                return {
                    **state,
                    'search_errors': ['No job description embedding available for search'],
                    'logs': state.get('logs', []) + [f"❌ Search: No job description embedding"]
                }
            
            logger.info(f"🔄 Starting semantic search with top_k={self.top_k}")
            
            # Perform similarity search
            results = collection.query(
                query_embeddings=[job_embedding],
                n_results=self.top_k,
                include=['metadatas', 'documents', 'distances']
            )
            
            logger.info(f"✅ ChromaDB query completed")
            logger.info(f"📊 Raw results: {len(results.get('ids', [[]])[0]) if results.get('ids') else 0} items")
            
            # Process search results
            search_results = []
            
            if results['ids'] and results['ids'][0]:
                logger.info(f"📋 Processing {len(results['ids'][0])} search results...")
                
                for i, (resume_id, metadata, document, distance) in enumerate(zip(
                    results['ids'][0], 
                    results['metadatas'][0], 
                    results['documents'][0], 
                    results['distances'][0]
                )):
                    # Convert distance to similarity score (Chroma DB returns distances, not similarities)
                    similarity_score = 1.0 - distance
                    
                    logger.info(f"📄 Result {i+1}: {metadata.get('filename', 'Unknown')} - Score: {similarity_score:.3f}")
                    
                    # Only include results above minimum threshold
                    if similarity_score >= self.min_match_score:
                        search_results.append({
                            'rank': i + 1,
                            'resume_id': resume_id,
                            'filename': metadata.get('filename', 'Unknown'),
                            'similarity_score': similarity_score,
                            'distance': distance,
                            'metadata': metadata,
                            'document': document
                        })
                        logger.info(f"✅ Added to results: {metadata.get('filename', 'Unknown')}")
                    else:
                        logger.info(f"❌ Below threshold: {metadata.get('filename', 'Unknown')} (score: {similarity_score:.3f})")
            else:
                logger.warning("❌ No results returned from ChromaDB query")
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 Search Summary:")
            logger.info(f"   - Total results found: {len(results['ids'][0]) if results.get('ids') else 0}")
            logger.info(f"   - Results above threshold: {len(search_results)}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ Search: {len(search_results)} results found in {duration:.2f}s")
            
            # IMPORTANT: Also set final_results for immediate use by scoring agent
            final_results = []
            
            # Get skill analysis data for integration
            skill_analysis = state.get('skill_analysis', [])
            skill_map = {analysis['filename']: analysis for analysis in skill_analysis}
            
            for result in search_results:
                filename = result.get('filename', 'Unknown')
                
                # Get skill analysis for this resume
                skill_data = skill_map.get(filename, {})
                
                final_result = {
                    **result,
                    'final_score': result.get('similarity_score', 0),
                    'final_rank': result.get('rank', 0),
                    'skill_match_percentage': skill_data.get('match_percentage', 0.0),
                    'skills_similarity': skill_data.get('skills_similarity', 0.0),
                    'experience_similarity': skill_data.get('experience_similarity', 0.0),
                    'section_average': skill_data.get('section_average', 0.0),
                    # Add actual skill analysis data
                    'matched_skills': skill_data.get('matched_skills', []),
                    'missing_skills': skill_data.get('missing_skills', []),
                    'extra_skills': skill_data.get('extra_skills', [])
                }
                final_results.append(final_result)
            
            logger.info(f"✅ Prepared {len(final_results)} final results for scoring")
            
            return {
                **state,
                'search_results': search_results,
                'final_results': final_results,  # Add this for immediate use
                'search_errors': [],
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"❌ Error in semantic search: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                **state,
                'search_results': [],
                'final_results': [],
                'search_errors': [f"Semantic search failed: {str(e)}"],
                'logs': state.get('logs', []) + [f"❌ Search: {str(e)}"]
            }
    
    def perform_hybrid_search(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform hybrid search combining semantic similarity with skill matching
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with hybrid search results
        """
        try:
            search_results = state.get('search_results', [])
            skill_analysis = state.get('skill_analysis', [])
            job_requirements = state.get('job_requirements', {})
            
            if not search_results:
                logger.warning("No semantic search results for hybrid search")
                return {
                    **state,
                    'hybrid_results': [],
                    'hybrid_errors': ['No semantic search results available']
                }
            
            if not skill_analysis:
                logger.warning("No skill analysis for hybrid search")
                return {
                    **state,
                    'hybrid_results': search_results,  # Fall back to semantic results
                    'hybrid_errors': ['No skill analysis available']
                }
            
            logger.info("Starting hybrid search combining semantic and skill matching")
            
            # Create filename to skill analysis mapping
            skill_map = {analysis['filename']: analysis for analysis in skill_analysis}
            
            hybrid_results = []
            
            for result in search_results:
                filename = result.get('filename', 'Unknown')
                semantic_score = result.get('similarity_score', 0)
                
                # Get skill analysis for this resume
                skill_data = skill_map.get(filename, {})
                skill_match_percentage = skill_data.get('match_percentage', 0)
                
                # Calculate hybrid score (weighted combination)
                semantic_weight = 0.7
                skill_weight = 0.3
                
                hybrid_score = (semantic_score * semantic_weight) + (skill_match_percentage * skill_weight)
                
                # Add skill information to result
                enhanced_result = {
                    **result,
                    'skill_match_percentage': skill_match_percentage,
                    'hybrid_score': hybrid_score,
                    'matched_skills': skill_data.get('matched_skills', []),
                    'missing_skills': skill_data.get('missing_skills', []),
                    'extra_skills': skill_data.get('extra_skills', [])
                }
                
                hybrid_results.append(enhanced_result)
            
            # Re-rank by hybrid score
            hybrid_results.sort(key=lambda x: x['hybrid_score'], reverse=True)
            
            # Update ranks
            for i, result in enumerate(hybrid_results):
                result['rank'] = i + 1
            
            logger.info(f"Hybrid search completed. {len(hybrid_results)} results ranked by hybrid score")
            
            return {
                **state,
                'hybrid_results': hybrid_results,
                'hybrid_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error in hybrid search: {str(e)}")
            return {
                **state,
                'hybrid_results': search_results,  # Fall back to semantic results
                'hybrid_errors': [f"Hybrid search failed: {str(e)}"]
            }
    
    def perform_section_specific_search(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform search using specific resume sections (skills, experience, etc.)
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with section-specific search results
        """
        try:
            collection = state.get('collection')
            job_embeddings = state.get('job_embeddings', {})
            resume_embeddings = state.get('resume_embeddings', [])
            
            if not collection or not job_embeddings or not resume_embeddings:
                logger.warning("Missing data for section-specific search")
                return {
                    **state,
                    'section_search_results': [],
                    'section_search_errors': ['Missing data for section-specific search']
                }
            
            logger.info("Starting section-specific search")
            
            # Get job skills embedding
            job_skills_embedding = job_embeddings.get('skills', [])
            if not job_skills_embedding:
                logger.warning("No job skills embedding for section search")
                return {
                    **state,
                    'section_search_results': [],
                    'section_search_errors': ['No job skills embedding available']
                }
            
            section_results = []
            
            for resume_embedding in resume_embeddings:
                filename = resume_embedding.get('filename', 'Unknown')
                section_embeddings = resume_embedding.get('section_embeddings', {})
                
                # Search by skills section
                skills_embedding = section_embeddings.get('skills', [])
                if skills_embedding:
                    skills_similarity = self.embedding_generator.calculate_similarity(
                        job_skills_embedding, 
                        skills_embedding
                    )
                else:
                    skills_similarity = 0.0
                
                # Search by experience section
                experience_embedding = section_embeddings.get('experience', [])
                if experience_embedding:
                    experience_similarity = self.embedding_generator.calculate_similarity(
                        job_skills_embedding,  # Use skills embedding for experience comparison
                        experience_embedding
                    )
                else:
                    experience_similarity = 0.0
                
                section_results.append({
                    'filename': filename,
                    'skills_similarity': skills_similarity,
                    'experience_similarity': experience_similarity,
                    'average_section_similarity': (skills_similarity + experience_similarity) / 2
                })
            
            # Sort by average section similarity
            section_results.sort(key=lambda x: x['average_section_similarity'], reverse=True)
            
            logger.info(f"Section-specific search completed for {len(section_results)} resumes")
            
            return {
                **state,
                'section_search_results': section_results,
                'section_search_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error in section-specific search: {str(e)}")
            return {
                **state,
                'section_search_results': [],
                'section_search_errors': [f"Section-specific search failed: {str(e)}"]
            }
    
    def rank_and_filter_results(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Rank and filter search results based on multiple criteria
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with ranked and filtered results
        """
        try:
            # Get all search results
            search_results = state.get('search_results', [])
            hybrid_results = state.get('hybrid_results', [])
            section_results = state.get('section_search_results', [])
            
            # Use hybrid results if available, otherwise use semantic results
            primary_results = hybrid_results if hybrid_results else search_results
            
            if not primary_results:
                logger.warning("No search results to rank and filter")
                return {
                    **state,
                    'final_results': [],
                    'ranking_errors': ['No search results to rank and filter']
                }
            
            logger.info(f"Ranking and filtering {len(primary_results)} results")
            
            # Apply similarity threshold filter
            filtered_results = [
                result for result in primary_results 
                if result.get('similarity_score', 0) >= self.similarity_threshold
            ]
            
            # Create filename to section results mapping
            section_map = {result['filename']: result for result in section_results}
            
            # Enhance results with section information
            enhanced_results = []
            
            for result in filtered_results:
                filename = result.get('filename', 'Unknown')
                section_data = section_map.get(filename, {})
                
                enhanced_result = {
                    **result,
                    'skills_similarity': section_data.get('skills_similarity', 0),
                    'experience_similarity': section_data.get('experience_similarity', 0),
                    'section_average': section_data.get('average_section_similarity', 0)
                }
                
                # Calculate final score (combine all metrics)
                semantic_score = result.get('similarity_score', 0)
                skill_score = result.get('skill_match_percentage', 0)
                section_score = enhanced_result.get('section_average', 0)
                
                # Weighted final score
                final_score = (
                    semantic_score * 0.5 + 
                    skill_score * 0.3 + 
                    section_score * 0.2
                )
                
                enhanced_result['final_score'] = final_score
                enhanced_results.append(enhanced_result)
            
            # Sort by final score
            enhanced_results.sort(key=lambda x: x['final_score'], reverse=True)
            
            # Update ranks
            for i, result in enumerate(enhanced_results):
                result['final_rank'] = i + 1
            
            logger.info(f"Ranking completed. {len(enhanced_results)} results after filtering")
            
            return {
                **state,
                'final_results': enhanced_results,
                'ranking_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error in ranking and filtering: {str(e)}")
            return {
                **state,
                'final_results': [],
                'ranking_errors': [f"Ranking and filtering failed: {str(e)}"]
            }
    
    def validate_search_results(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate search results and determine next steps
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with validation results
        """
        import time
        start_time = time.time()
        
        logger.info("🔍 STAGE 5.5: Validating Search Results")
        logger.info("=" * 50)
        
        final_results = state.get('final_results', [])
        search_results = state.get('search_results', [])
        search_errors = state.get('search_errors', [])
        hybrid_errors = state.get('hybrid_errors', [])
        
        logger.info(f"📊 Final results: {len(final_results)}")
        logger.info(f"📊 Search results: {len(search_results)}")
        logger.info(f"📊 Search errors: {len(search_errors)}")
        logger.info(f"📊 Hybrid errors: {len(hybrid_errors)}")
        
        # Check for search errors
        all_errors = search_errors + hybrid_errors
        if all_errors:
            logger.error(f"❌ Search errors found: {all_errors}")
            return {
                **state,
                'workflow_status': 'failed',
                'error_message': f"Search failed: {'; '.join(all_errors)}",
                'logs': state.get('logs', []) + [f"❌ Search Validation: {len(all_errors)} errors found"]
            }
        
        # Check if we have results - prioritize final_results, then search_results
        if not final_results and not search_results:
            logger.warning("❌ No search results found")
            return {
                **state,
                'workflow_status': 'warning',
                'warning_message': 'No matching resumes found',
                'logs': state.get('logs', []) + [f"❌ Search Validation: No results found"]
            }
        
        # Use final_results if available, otherwise use search_results
        results_to_validate = final_results if final_results else search_results
        
        logger.info(f"📋 Validating {len(results_to_validate)} results")
        
        # Check result quality
        if results_to_validate:
            top_score = results_to_validate[0].get('final_score', results_to_validate[0].get('similarity_score', 0))
            avg_score = sum(result.get('final_score', result.get('similarity_score', 0)) for result in results_to_validate) / len(results_to_validate)
            
            logger.info(f"📈 Result Quality:")
            logger.info(f"   - Top score: {top_score:.3f}")
            logger.info(f"   - Average score: {avg_score:.3f}")
            logger.info(f"   - Total matches: {len(results_to_validate)}")
            
            # Log top results
            for i, result in enumerate(results_to_validate[:3]):
                filename = result.get('filename', 'Unknown')
                score = result.get('final_score', result.get('similarity_score', 0))
                logger.info(f"   - #{i+1}: {filename} (score: {score:.3f})")
        
        end_time = time.time()
        duration = end_time - start_time
        
        logger.info("=" * 50)
        logger.info(f"📈 Search Validation Summary:")
        logger.info(f"   - Results validated: {len(results_to_validate)}")
        logger.info(f"   - Duration: {duration:.2f} seconds")
        logger.info("=" * 50)
        
        # Update logs
        logs = state.get('logs', [])
        logs.append(f"✅ Search Validation: {len(results_to_validate)} results validated in {duration:.2f}s")
        
        logger.info(f"✅ Search validation passed. {len(results_to_validate)} results ready for scoring")
        
        return {
            **state,
            'workflow_status': 'success',
            'next_step': 'scoring_analysis',
            'top_match_score': top_score if 'top_score' in locals() else 0,
            'average_match_score': avg_score if 'avg_score' in locals() else 0,
            'total_matches': len(results_to_validate),
            'logs': logs
        }
    
    def get_semantic_search_node(self):
        """Get the semantic search node for LangGraph"""
        return self.perform_semantic_search
    
    def get_hybrid_search_node(self):
        """Get the hybrid search node for LangGraph"""
        return self.perform_hybrid_search
    
    def get_section_search_node(self):
        """Get the section-specific search node for LangGraph"""
        return self.perform_section_specific_search
    
    def get_ranking_node(self):
        """Get the ranking and filtering node for LangGraph"""
        return self.rank_and_filter_results
    
    def get_validation_node(self):
        """Get the validation node for LangGraph"""
        return self.validate_search_results
