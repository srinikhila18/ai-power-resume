"""
Embedding utilities for Gemini API integration and vector operations
"""
import google.generativeai as genai
import numpy as np
import logging
from typing import List, Dict, Optional, Union
from config.settings import GEMINI_API_KEY, EMBEDDING_MODEL

logger = logging.getLogger(__name__)

class EmbeddingGenerator:
    """Handles embedding generation using Gemini API"""
    
    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=GEMINI_API_KEY)
        # Store the model name for embedding generation
        self.embedding_model_name = EMBEDDING_MODEL
        logger.info("Initialized Gemini 2.0 embedding model")
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            List of float values representing the embedding
        """
        try:
            # Clean and prepare text
            cleaned_text = self._preprocess_text(text)
            logger.debug(f"🔄 Generating embedding for text: {len(cleaned_text)} characters")
            
            # Generate embedding using the correct method for Gemini 2.0
            logger.debug(f"🔄 Calling genai.embed_content with model: {self.embedding_model_name}")
            embedding = genai.embed_content(
                model=self.embedding_model_name,
                content=cleaned_text,
                task_type="retrieval_document"
            )
            
            # Convert to list of floats
            embedding_list = embedding['embedding']
            
            logger.debug(f"✅ Generated embedding of dimension: {len(embedding_list)}")
            return embedding_list
            
        except Exception as e:
            logger.error(f"❌ Error generating embedding: {str(e)}")
            logger.error(f"Text length: {len(text) if text else 0}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            raise
    
    def generate_batch_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embeddings
        """
        embeddings = []
        
        for i, text in enumerate(texts):
            try:
                embedding = self.generate_embedding(text)
                embeddings.append(embedding)
                logger.debug(f"Generated embedding {i+1}/{len(texts)}")
            except Exception as e:
                logger.error(f"Error generating embedding for text {i}: {str(e)}")
                # Add zero embedding as fallback
                embeddings.append([0.0] * 768)  # Assuming 768 dimensions
        
        return embeddings
    
    def generate_resume_embeddings(self, resume_data: Dict[str, any]) -> Dict[str, any]:
        """
        Generate embeddings for different sections of a resume
        
        Args:
            resume_data: Dictionary containing resume sections
            
        Returns:
            Dictionary with section embeddings
        """
        embeddings = {}
        
        # Generate embedding for full text
        if resume_data.get('text'):
            embeddings['full_text'] = self.generate_embedding(resume_data['text'])
        
        # Generate embeddings for individual sections
        sections = resume_data.get('sections', {})
        for section_name, section_text in sections.items():
            if section_text and len(section_text.strip()) > 10:  # Minimum text length
                try:
                    embeddings[section_name] = self.generate_embedding(section_text)
                except Exception as e:
                    logger.warning(f"Error generating embedding for section {section_name}: {str(e)}")
        
        return embeddings
    
    def generate_job_embedding(self, job_description: str, extracted_skills: List[str] = None) -> Dict[str, any]:
        """
        Generate embeddings for job description and extracted skills
        
        Args:
            job_description: Full job description text
            extracted_skills: List of extracted skills
            
        Returns:
            Dictionary with job embeddings
        """
        logger.info("🔄 Starting job embedding generation in EmbeddingGenerator")
        logger.info(f"📝 Job description length: {len(job_description)} characters")
        logger.info(f"📋 Extracted skills count: {len(extracted_skills) if extracted_skills else 0}")
        
        embeddings = {}
        
        # Generate embedding for full job description
        if job_description:
            logger.info("🔄 Generating embedding for full job description...")
            try:
                embeddings['full_description'] = self.generate_embedding(job_description)
                logger.info(f"✅ Full description embedding: {len(embeddings['full_description'])} dimensions")
            except Exception as e:
                logger.error(f"❌ Error generating full description embedding: {str(e)}")
                embeddings['full_description'] = []
        else:
            logger.warning("❌ No job description provided")
            embeddings['full_description'] = []
        
        # Generate embedding for skills
        if extracted_skills:
            logger.info("🔄 Generating embedding for extracted skills...")
            try:
                skills_text = ', '.join(extracted_skills)
                logger.info(f"📋 Skills text: {skills_text[:100]}...")
                embeddings['skills'] = self.generate_embedding(skills_text)
                logger.info(f"✅ Skills embedding: {len(embeddings['skills'])} dimensions")
            except Exception as e:
                logger.error(f"❌ Error generating skills embedding: {str(e)}")
                embeddings['skills'] = []
        else:
            logger.warning("❌ No extracted skills provided")
            embeddings['skills'] = []
        
        logger.info(f"✅ Job embedding generation completed. Keys: {list(embeddings.keys())}")
        return embeddings
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        try:
            # Convert to numpy arrays
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            # Calculate cosine similarity
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {str(e)}")
            return 0.0
    
    def calculate_batch_similarities(self, query_embedding: List[float], 
                                   candidate_embeddings: List[List[float]]) -> List[float]:
        """
        Calculate similarities between query embedding and multiple candidate embeddings
        
        Args:
            query_embedding: Query embedding vector
            candidate_embeddings: List of candidate embedding vectors
            
        Returns:
            List of similarity scores
        """
        similarities = []
        
        for candidate_embedding in candidate_embeddings:
            similarity = self.calculate_similarity(query_embedding, candidate_embedding)
            similarities.append(similarity)
        
        return similarities
    
    def rank_by_similarity(self, query_embedding: List[float], 
                          candidates: List[Dict[str, any]], 
                          embedding_key: str = 'full_text') -> List[Dict[str, any]]:
        """
        Rank candidates by similarity to query embedding
        
        Args:
            query_embedding: Query embedding vector
            candidates: List of candidate dictionaries with embeddings
            embedding_key: Key to access embedding in candidate dict
            
        Returns:
            List of candidates ranked by similarity (highest first)
        """
        ranked_candidates = []
        
        for candidate in candidates:
            if embedding_key in candidate:
                similarity = self.calculate_similarity(query_embedding, candidate[embedding_key])
                ranked_candidates.append({
                    **candidate,
                    'similarity_score': similarity
                })
        
        # Sort by similarity score (descending)
        ranked_candidates.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return ranked_candidates
    
    def _preprocess_text(self, text: str) -> str:
        """
        Preprocess text before embedding generation
        
        Args:
            text: Raw text
            
        Returns:
            Preprocessed text
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Truncate if too long (Gemini has limits)
        max_length = 8000  # Conservative limit
        if len(text) > max_length:
            text = text[:max_length]
        
        return text
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings generated by this model
        
        Returns:
            Embedding dimension
        """
        # Test embedding to get dimension
        test_text = "test"
        test_embedding = self.generate_embedding(test_text)
        return len(test_embedding)


class VectorOperations:
    """Utility class for vector operations"""
    
    @staticmethod
    def normalize_vector(vector: List[float]) -> List[float]:
        """
        Normalize a vector to unit length
        
        Args:
            vector: Input vector
            
        Returns:
            Normalized vector
        """
        vec = np.array(vector)
        norm = np.linalg.norm(vec)
        
        if norm == 0:
            return [0.0] * len(vector)
        
        normalized = vec / norm
        return normalized.tolist()
    
    @staticmethod
    def average_embeddings(embeddings: List[List[float]]) -> List[float]:
        """
        Calculate average of multiple embeddings
        
        Args:
            embeddings: List of embedding vectors
            
        Returns:
            Average embedding vector
        """
        if not embeddings:
            return []
        
        # Convert to numpy array and calculate mean
        embeddings_array = np.array(embeddings)
        average = np.mean(embeddings_array, axis=0)
        
        return average.tolist()
    
    @staticmethod
    def weighted_average_embeddings(embeddings: List[List[float]], 
                                  weights: List[float]) -> List[float]:
        """
        Calculate weighted average of embeddings
        
        Args:
            embeddings: List of embedding vectors
            weights: List of weights for each embedding
            
        Returns:
            Weighted average embedding vector
        """
        if not embeddings or len(embeddings) != len(weights):
            return []
        
        # Normalize weights
        total_weight = sum(weights)
        if total_weight == 0:
            return []
        
        normalized_weights = [w / total_weight for w in weights]
        
        # Calculate weighted average
        weighted_sum = np.zeros(len(embeddings[0]))
        for embedding, weight in zip(embeddings, normalized_weights):
            weighted_sum += np.array(embedding) * weight
        
        return weighted_sum.tolist()
    
    @staticmethod
    def find_nearest_neighbors(query_embedding: List[float], 
                              candidate_embeddings: List[List[float]], 
                              k: int = 5) -> List[int]:
        """
        Find k nearest neighbors using cosine similarity
        
        Args:
            query_embedding: Query embedding vector
            candidate_embeddings: List of candidate embedding vectors
            k: Number of nearest neighbors to return
            
        Returns:
            List of indices of k nearest neighbors
        """
        similarities = []
        
        for i, candidate_embedding in enumerate(candidate_embeddings):
            # Calculate cosine similarity
            vec1 = np.array(query_embedding)
            vec2 = np.array(candidate_embedding)
            
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                similarity = 0.0
            else:
                similarity = dot_product / (norm1 * norm2)
            
            similarities.append((i, similarity))
        
        # Sort by similarity (descending) and return top k indices
        similarities.sort(key=lambda x: x[1], reverse=True)
        return [idx for idx, _ in similarities[:k]]
