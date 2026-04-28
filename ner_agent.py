"""
NER Agent for skill extraction from job descriptions
"""
from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
from utils.ner_utils import SkillExtractor
import logging

logger = logging.getLogger(__name__)

class NERAgent:
    """Agent responsible for Named Entity Recognition and skill extraction"""
    
    def __init__(self):
        self.skill_extractor = SkillExtractor()
    
    def extract_job_skills(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract skills and requirements from job description
        
        Args:
            state: Current workflow state containing job description
            
        Returns:
            Updated state with extracted job requirements
        """
        import time
        start_time = time.time()
        
        logger.info("🔧 STAGE 2: Starting Job Skills Extraction")
        logger.info("=" * 50)
        
        try:
            job_description = state.get('job_description', '')
            
            logger.info(f"📝 Job description length: {len(job_description)} characters")
            
            if not job_description.strip():
                logger.warning("❌ No job description provided for skill extraction")
                return {
                    **state,
                    'job_requirements': {},
                    'job_skills': [],  # Add empty job_skills for consistency
                    'extraction_errors': ['No job description provided'],
                    'logs': state.get('logs', []) + [f"❌ Job Skills: No job description provided"]
                }
            
            logger.info("🔄 Starting skill extraction from job description...")
            
            # Extract comprehensive job requirements using new method
            logger.info("🔍 Calling enhanced skill extractor...")
            extracted_skills = self.skill_extractor.extract_skills_from_text(job_description)
            logger.info("✅ Enhanced skill extraction completed")
            
            # Create job requirements structure
            job_requirements = {
                'skills': extracted_skills,
                'experience_years': [],
                'education_level': [],
                'required_skills': extracted_skills,
                'preferred_skills': []
            }
            
            # Log extraction results
            skills_count = len(job_requirements.get('skills', []))
            experience_count = len(job_requirements.get('experience_years', []))
            education_count = len(job_requirements.get('education_level', []))
            
            logger.info("📊 Job Requirements Summary:")
            logger.info(f"   - Skills found: {skills_count}")
            logger.info(f"   - Experience requirements: {experience_count}")
            logger.info(f"   - Education requirements: {education_count}")
            
            # Log some sample skills
            if skills_count > 0:
                sample_skills = job_requirements.get('skills', [])[:5]
                logger.info(f"   - Sample skills: {', '.join(sample_skills)}")
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 Job Skills Extraction Summary:")
            logger.info(f"   - Skills extracted: {skills_count}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ Job Skills: {skills_count} skills extracted in {duration:.2f}s")
            
            return {
                **state,
                'job_requirements': job_requirements,
                'job_skills': extracted_skills,  # Add job_skills for consistency
                'extraction_errors': [],
                'skills_extracted': skills_count,
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"Error in NER agent: {str(e)}")
            return {
                **state,
                'job_requirements': {},
                'job_skills': [],  # Add empty job_skills for consistency
                'extraction_errors': [f"Skill extraction failed: {str(e)}"]
            }
    
    def extract_resume_skills(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract skills from parsed resumes
        
        Args:
            state: Current workflow state containing parsed resumes
            
        Returns:
            Updated state with resume skills
        """
        try:
            parsed_resumes = state.get('parsed_resumes', [])
            
            if not parsed_resumes:
                logger.warning("No parsed resumes for skill extraction")
                return {
                    **state,
                    'resume_skills': [],
                    'skill_extraction_errors': ['No parsed resumes available']
                }
            
            logger.info(f"Starting skill extraction from {len(parsed_resumes)} resumes")
            
            resume_skills = []
            extraction_errors = []
            
            for resume in parsed_resumes:
                try:
                    resume_text = resume.get('text', '')
                    if resume_text:
                        # Extract skills from resume text using enhanced method
                        skills = self.skill_extractor.extract_skills_from_text(resume_text)
                        
                        resume_skills.append({
                            'filename': resume.get('filename', 'Unknown'),
                            'skills': skills,
                            'categorized_skills': self.skill_extractor.categorize_skills(skills),
                            'skills_count': len(skills)
                        })
                        
                        logger.debug(f"Extracted {len(skills)} skills from {resume.get('filename', 'Unknown')}")
                    else:
                        extraction_errors.append(f"No text content in {resume.get('filename', 'Unknown')}")
                        
                except Exception as e:
                    error_msg = f"Error extracting skills from {resume.get('filename', 'Unknown')}: {str(e)}"
                    extraction_errors.append(error_msg)
                    logger.error(error_msg)
            
            logger.info(f"Resume skill extraction completed. {len(resume_skills)} successful, {len(extraction_errors)} errors")
            
            return {
                **state,
                'resume_skills': resume_skills,
                'skill_extraction_errors': extraction_errors
            }
            
        except Exception as e:
            logger.error(f"Error in resume skill extraction: {str(e)}")
            return {
                **state,
                'resume_skills': [],
                'skill_extraction_errors': [f"Resume skill extraction failed: {str(e)}"]
            }
    
    def analyze_skill_matches(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze skill matches between job requirements and resume skills
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with skill match analysis
        """
        try:
            job_requirements = state.get('job_requirements', {})
            resume_skills = state.get('resume_skills', [])
            
            if not job_requirements or not resume_skills:
                logger.warning("Missing job requirements or resume skills for analysis")
                return {
                    **state,
                    'skill_analysis': [],
                    'analysis_errors': ['Missing data for skill analysis']
                }
            
            job_skills = set(skill.lower() for skill in job_requirements.get('skills', []))
            logger.info(f"Analyzing skill matches for {len(resume_skills)} resumes against {len(job_skills)} job skills")
            
            skill_analysis = []
            
            for resume_skill_data in resume_skills:
                resume_skills_set = set(skill.lower() for skill in resume_skill_data.get('skills', []))
                
                # Calculate skill matches
                matched_skills = job_skills.intersection(resume_skills_set)
                missing_skills = job_skills - resume_skills_set
                extra_skills = resume_skills_set - job_skills
                
                # Calculate match percentage
                match_percentage = len(matched_skills) / len(job_skills) if job_skills else 0
                
                analysis = {
                    'filename': resume_skill_data.get('filename', 'Unknown'),
                    'matched_skills': list(matched_skills),
                    'missing_skills': list(missing_skills),
                    'extra_skills': list(extra_skills),
                    'match_percentage': match_percentage,
                    'total_job_skills': len(job_skills),
                    'total_resume_skills': len(resume_skills_set)
                }
                
                skill_analysis.append(analysis)
                
                logger.debug(f"Skill analysis for {resume_skill_data.get('filename', 'Unknown')}: {match_percentage:.2%} match")
            
            # Sort by match percentage
            skill_analysis.sort(key=lambda x: x['match_percentage'], reverse=True)
            
            logger.info(f"Skill analysis completed for {len(skill_analysis)} resumes")
            
            return {
                **state,
                'skill_analysis': skill_analysis,
                'analysis_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error in skill analysis: {str(e)}")
            return {
                **state,
                'skill_analysis': [],
                'analysis_errors': [f"Skill analysis failed: {str(e)}"]
            }
    
    def validate_extraction_results(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate extraction results and determine next steps
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with validation results
        """
        job_requirements = state.get('job_requirements', {})
        resume_skills = state.get('resume_skills', [])
        skill_analysis = state.get('skill_analysis', [])
        
        # Check if we have job requirements
        if not job_requirements.get('skills'):
            logger.warning("No skills extracted from job description")
            return {
                **state,
                'workflow_status': 'warning',
                'warning_message': 'No skills found in job description'
            }
        
        # Check if we have resume skills
        if not resume_skills:
            logger.warning("No skills extracted from resumes")
            return {
                **state,
                'workflow_status': 'warning',
                'warning_message': 'No skills found in resumes'
            }
        
        # Check skill analysis results
        if skill_analysis:
            best_match = skill_analysis[0]['match_percentage']
            avg_match = sum(analysis['match_percentage'] for analysis in skill_analysis) / len(skill_analysis)
            
            logger.info(f"Skill analysis validation passed. Best match: {best_match:.2%}, Average match: {avg_match:.2%}")
            
            return {
                **state,
                'workflow_status': 'success',
                'next_step': 'embedding_generation',
                'best_skill_match': best_match,
                'average_skill_match': avg_match
            }
        
        return {
            **state,
            'workflow_status': 'success',
            'next_step': 'embedding_generation'
        }
    
    def get_job_skills_node(self):
        """Get the job skills extraction node for LangGraph"""
        return self.extract_job_skills
    
    def get_resume_skills_node(self):
        """Get the resume skills extraction node for LangGraph"""
        return self.extract_resume_skills
    
    def get_skill_analysis_node(self):
        """Get the skill analysis node for LangGraph"""
        return self.analyze_skill_matches
    
    def get_validation_node(self):
        """Get the validation node for LangGraph"""
        return self.validate_extraction_results
