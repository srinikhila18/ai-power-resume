"""
Scoring Agent for detailed analysis and recommendations
"""
from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
import logging

logger = logging.getLogger(__name__)

class ScoringAgent:
    """Agent responsible for detailed scoring, analysis, and recommendations"""
    
    def __init__(self):
        self.score_weights = {
            'semantic_similarity': 0.4,
            'skill_match': 0.3,
            'section_alignment': 0.2,
            'experience_relevance': 0.1
        }
    
    def calculate_detailed_scores(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate detailed scores for each resume match
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with detailed scores
        """
        import time
        start_time = time.time()
        
        logger.info("📊 STAGE 6: Starting Detailed Scoring")
        logger.info("=" * 50)
        
        try:
            final_results = state.get('final_results', [])
            search_results = state.get('search_results', [])
            job_requirements = state.get('job_requirements', {})
            
            logger.info(f"📊 Final results: {len(final_results)}")
            logger.info(f"📊 Search results: {len(search_results)}")
            logger.info(f"📊 Job requirements: {len(job_requirements) if job_requirements else 0} keys")
            
            # Use final_results if available, otherwise use search_results
            results_to_score = final_results if final_results else search_results
            
            if not results_to_score:
                logger.warning("❌ No results for detailed scoring")
                return {
                    **state,
                    'detailed_scores': [],
                    'scoring_errors': ['No final results for detailed scoring'],
                    'logs': state.get('logs', []) + [f"❌ Scoring: No results available"]
                }
            
            logger.info(f"🔄 Calculating detailed scores for {len(results_to_score)} results")
            
            detailed_scores = []
            
            for i, result in enumerate(results_to_score):
                try:
                    filename = result.get('filename', 'Unknown')
                    logger.info(f"📄 Scoring result {i+1}/{len(results_to_score)}: {filename}")
                    
                    # Extract base scores
                    semantic_score = result.get('similarity_score', 0)
                    skill_match_percentage = result.get('skill_match_percentage', 0)
                    section_average = result.get('section_average', 0)
                    
                    # Calculate experience relevance
                    experience_similarity = result.get('experience_similarity', 0)
                    
                    logger.info(f"   - Semantic score: {semantic_score:.3f}")
                    logger.info(f"   - Skill match: {skill_match_percentage:.3f}")
                    logger.info(f"   - Section average: {section_average:.3f}")
                    logger.info(f"   - Experience similarity: {experience_similarity:.3f}")
                    
                    # Calculate weighted score
                    weighted_score = (
                        semantic_score * self.score_weights['semantic_similarity'] +
                        skill_match_percentage * self.score_weights['skill_match'] +
                        section_average * self.score_weights['section_alignment'] +
                        experience_similarity * self.score_weights['experience_relevance']
                    )
                    
                    logger.info(f"   - Weighted score: {weighted_score:.3f}")
                    
                    # Determine score category
                    if weighted_score >= 0.8:
                        score_category = "Excellent Match"
                        recommendation = "Strong candidate - Highly recommended"
                    elif weighted_score >= 0.6:
                        score_category = "Good Match"
                        recommendation = "Good candidate - Recommended"
                    elif weighted_score >= 0.4:
                        score_category = "Fair Match"
                        recommendation = "Moderate candidate - Consider with reservations"
                    else:
                        score_category = "Poor Match"
                        recommendation = "Weak candidate - Not recommended"
                    
                    logger.info(f"   - Category: {score_category}")
                    
                    detailed_score = {
                        'filename': result.get('filename', 'Unknown'),
                        'final_rank': result.get('final_rank', result.get('rank', i + 1)),
                        'weighted_score': weighted_score,
                        'score_category': score_category,
                        'recommendation': recommendation,
                        'score_breakdown': {
                            'semantic_similarity': semantic_score,
                            'skill_match': skill_match_percentage,
                            'section_alignment': section_average,
                            'experience_relevance': experience_similarity
                        },
                        'skill_analysis': {
                            'matched_skills': result.get('matched_skills', []),
                            'missing_skills': result.get('missing_skills', []),
                            'extra_skills': result.get('extra_skills', [])
                        }
                    }
                    
                    detailed_scores.append(detailed_score)
                    logger.info(f"✅ Scored: {filename} - {score_category}")
                    
                except Exception as e:
                    logger.error(f"❌ Error calculating detailed score for {result.get('filename', 'Unknown')}: {str(e)}")
                    continue
            
            # Sort by weighted score
            detailed_scores.sort(key=lambda x: x['weighted_score'], reverse=True)
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 Scoring Summary:")
            logger.info(f"   - Results scored: {len(detailed_scores)}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            if detailed_scores:
                top_score = detailed_scores[0]['weighted_score']
                avg_score = sum(score['weighted_score'] for score in detailed_scores) / len(detailed_scores)
                logger.info(f"   - Top score: {top_score:.3f}")
                logger.info(f"   - Average score: {avg_score:.3f}")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ Scoring: {len(detailed_scores)} results scored in {duration:.2f}s")
            
            logger.info(f"✅ Detailed scoring completed for {len(detailed_scores)} results")
            
            return {
                **state,
                'detailed_scores': detailed_scores,
                'scoring_errors': [],
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"❌ Error in detailed scoring: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                **state,
                'detailed_scores': [],
                'scoring_errors': [f"Detailed scoring failed: {str(e)}"],
                'logs': state.get('logs', []) + [f"❌ Scoring: {str(e)}"]
            }
    
    def generate_recommendations(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate detailed recommendations for each candidate
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with recommendations
        """
        import time
        start_time = time.time()
        
        logger.info("💡 STAGE 7: Generating Recommendations")
        logger.info("=" * 50)
        
        try:
            detailed_scores = state.get('detailed_scores', [])
            job_requirements = state.get('job_requirements', {})
            
            logger.info(f"📊 Detailed scores: {len(detailed_scores)}")
            logger.info(f"📊 Job requirements: {len(job_requirements) if job_requirements else 0} keys")
            
            if not detailed_scores:
                logger.warning("❌ No detailed scores for recommendations")
                return {
                    **state,
                    'recommendations': [],
                    'recommendation_errors': ['No detailed scores for recommendations'],
                    'logs': state.get('logs', []) + [f"❌ Recommendations: No detailed scores available"]
                }
            
            logger.info(f"🔄 Generating recommendations for {len(detailed_scores)} candidates")
            
            recommendations = []
            
            for i, score in enumerate(detailed_scores):
                try:
                    filename = score.get('filename', 'Unknown')
                    weighted_score = score.get('weighted_score', 0)
                    skill_analysis = score.get('skill_analysis', {})
                    
                    logger.info(f"📄 Generating recommendation {i+1}/{len(detailed_scores)}: {filename}")
                    logger.info(f"   - Weighted score: {weighted_score:.3f}")
                    
                    # Generate improvement suggestions
                    improvement_suggestions = self._generate_improvement_suggestions(
                        skill_analysis, 
                        job_requirements
                    )
                    
                    # Generate strengths
                    strengths = self._identify_strengths(skill_analysis, score.get('score_breakdown', {}))
                    
                    # Generate weaknesses
                    weaknesses = self._identify_weaknesses(skill_analysis, score.get('score_breakdown', {}))
                    
                    logger.info(f"   - Strengths: {len(strengths)} identified")
                    logger.info(f"   - Weaknesses: {len(weaknesses)} identified")
                    logger.info(f"   - Improvement suggestions: {len(improvement_suggestions)} generated")
                    
                    recommendation = {
                        'filename': filename,
                        'rank': score.get('final_rank', 0),
                        'overall_score': weighted_score,
                        'category': score.get('score_category', 'Unknown'),
                        'recommendation': score.get('recommendation', ''),
                        'strengths': strengths,
                        'weaknesses': weaknesses,
                        'improvement_suggestions': improvement_suggestions,
                        'skill_gaps': {
                            'missing_skills': skill_analysis.get('missing_skills', []),
                            'matched_skills': skill_analysis.get('matched_skills', []),
                            'extra_skills': skill_analysis.get('extra_skills', [])
                        }
                    }
                    
                    recommendations.append(recommendation)
                    logger.info(f"✅ Recommendation generated: {filename}")
                    
                except Exception as e:
                    logger.error(f"❌ Error generating recommendation for {score.get('filename', 'Unknown')}: {str(e)}")
                    continue
            
            end_time = time.time()
            duration = end_time - start_time
            
            logger.info("=" * 50)
            logger.info(f"📈 Recommendations Summary:")
            logger.info(f"   - Recommendations generated: {len(recommendations)}")
            logger.info(f"   - Duration: {duration:.2f} seconds")
            logger.info("=" * 50)
            
            # Update logs
            logs = state.get('logs', [])
            logs.append(f"✅ Recommendations: {len(recommendations)} recommendations generated in {duration:.2f}s")
            
            logger.info(f"✅ Recommendations generation completed for {len(recommendations)} candidates")
            
            return {
                **state,
                'recommendations': recommendations,
                'recommendation_errors': [],
                'logs': logs
            }
            
        except Exception as e:
            logger.error(f"❌ Error in recommendations generation: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                **state,
                'recommendations': [],
                'recommendation_errors': [f"Recommendations generation failed: {str(e)}"],
                'logs': state.get('logs', []) + [f"❌ Recommendations: {str(e)}"]
            }
    
    def create_summary_report(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a comprehensive summary report
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with summary report
        """
        try:
            recommendations = state.get('recommendations', [])
            job_requirements = state.get('job_requirements', {})
            detailed_scores = state.get('detailed_scores', [])
            
            if not recommendations:
                logger.warning("No recommendations for summary report")
                return {
                    **state,
                    'summary_report': {},
                    'report_errors': ['No recommendations for summary report']
                }
            
            logger.info("Creating comprehensive summary report")
            
            # Calculate statistics
            total_candidates = len(recommendations)
            excellent_matches = len([r for r in recommendations if r.get('overall_score', 0) >= 0.8])
            good_matches = len([r for r in recommendations if 0.6 <= r.get('overall_score', 0) < 0.8])
            fair_matches = len([r for r in recommendations if 0.4 <= r.get('overall_score', 0) < 0.6])
            poor_matches = len([r for r in recommendations if r.get('overall_score', 0) < 0.4])
            
            # Calculate average scores
            avg_score = sum(r.get('overall_score', 0) for r in recommendations) / total_candidates if total_candidates > 0 else 0
            top_score = max(r.get('overall_score', 0) for r in recommendations) if recommendations else 0
            
            # Identify most common missing skills
            all_missing_skills = []
            for rec in recommendations:
                all_missing_skills.extend(rec.get('skill_gaps', {}).get('missing_skills', []))
            
            skill_frequency = {}
            for skill in all_missing_skills:
                skill_frequency[skill] = skill_frequency.get(skill, 0) + 1
            
            most_missing_skills = sorted(skill_frequency.items(), key=lambda x: x[1], reverse=True)[:5]
            
            # Create summary report
            summary_report = {
                'executive_summary': {
                    'total_candidates': total_candidates,
                    'excellent_matches': excellent_matches,
                    'good_matches': good_matches,
                    'fair_matches': fair_matches,
                    'poor_matches': poor_matches,
                    'average_score': avg_score,
                    'top_score': top_score
                },
                'top_candidates': recommendations[:3],  # Top 3 candidates
                'skill_analysis': {
                    'most_missing_skills': most_missing_skills,
                    'total_required_skills': len(job_requirements.get('skills', [])),
                    'average_skill_match': sum(r.get('skill_gaps', {}).get('matched_skills', []) for r in recommendations) / total_candidates if total_candidates > 0 else 0
                },
                'recommendations_summary': {
                    'highly_recommended': len([r for r in recommendations if 'Highly recommended' in r.get('recommendation', '')]),
                    'recommended': len([r for r in recommendations if 'Recommended' in r.get('recommendation', '')]),
                    'consider_with_reservations': len([r for r in recommendations if 'Consider with reservations' in r.get('recommendation', '')]),
                    'not_recommended': len([r for r in recommendations if 'Not recommended' in r.get('recommendation', '')])
                }
            }
            
            logger.info("Summary report created successfully")
            
            return {
                **state,
                'summary_report': summary_report,
                'report_errors': []
            }
            
        except Exception as e:
            logger.error(f"Error in summary report creation: {str(e)}")
            return {
                **state,
                'summary_report': {},
                'report_errors': [f"Summary report creation failed: {str(e)}"]
            }
    
    def _generate_improvement_suggestions(self, skill_analysis: Dict[str, Any], job_requirements: Dict[str, Any]) -> List[str]:
        """Generate improvement suggestions based on skill gaps"""
        suggestions = []
        missing_skills = skill_analysis.get('missing_skills', [])
        
        if missing_skills:
            suggestions.append(f"Consider adding these missing skills: {', '.join(missing_skills[:3])}")
        
        # Add general suggestions based on missing skills
        if any('python' in skill.lower() for skill in missing_skills):
            suggestions.append("Consider learning Python programming fundamentals")
        
        if any('aws' in skill.lower() for skill in missing_skills):
            suggestions.append("Consider obtaining AWS certification or cloud computing experience")
        
        if any('react' in skill.lower() for skill in missing_skills):
            suggestions.append("Consider learning React.js or modern frontend frameworks")
        
        return suggestions
    
    def _identify_strengths(self, skill_analysis: Dict[str, Any], score_breakdown: Dict[str, Any]) -> List[str]:
        """Identify candidate strengths"""
        strengths = []
        
        matched_skills = skill_analysis.get('matched_skills', [])
        if len(matched_skills) > 5:
            strengths.append(f"Strong skill match with {len(matched_skills)} required skills")
        
        semantic_score = score_breakdown.get('semantic_similarity', 0)
        if semantic_score > 0.7:
            strengths.append("High semantic similarity to job requirements")
        
        extra_skills = skill_analysis.get('extra_skills', [])
        if extra_skills:
            strengths.append(f"Additional valuable skills: {', '.join(extra_skills[:3])}")
        
        return strengths
    
    def _identify_weaknesses(self, skill_analysis: Dict[str, Any], score_breakdown: Dict[str, Any]) -> List[str]:
        """Identify candidate weaknesses"""
        weaknesses = []
        
        missing_skills = skill_analysis.get('missing_skills', [])
        if missing_skills:
            weaknesses.append(f"Missing {len(missing_skills)} required skills")
        
        semantic_score = score_breakdown.get('semantic_similarity', 0)
        if semantic_score < 0.5:
            weaknesses.append("Low semantic similarity to job requirements")
        
        skill_match = score_breakdown.get('skill_match', 0)
        if skill_match < 0.3:
            weaknesses.append("Poor skill alignment with job requirements")
        
        return weaknesses
    
    def validate_scoring_results(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate scoring results and determine final workflow status
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with final validation results
        """
        detailed_scores = state.get('detailed_scores', [])
        recommendations = state.get('recommendations', [])
        summary_report = state.get('summary_report', {})
        
        # Check if we have scoring results
        if not detailed_scores:
            logger.error("No detailed scores generated")
            return {
                **state,
                'workflow_status': 'failed',
                'error_message': 'No detailed scores generated'
            }
        
        # Check if we have recommendations
        if not recommendations:
            logger.warning("No recommendations generated")
            return {
                **state,
                'workflow_status': 'warning',
                'warning_message': 'No recommendations generated'
            }
        
        # Check result quality
        top_score = max(score.get('weighted_score', 0) for score in detailed_scores) if detailed_scores else 0
        avg_score = sum(score.get('weighted_score', 0) for score in detailed_scores) / len(detailed_scores) if detailed_scores else 0
        
        logger.info(f"Scoring validation passed. Top score: {top_score:.3f}, Average score: {avg_score:.3f}")
        
        return {
            **state,
            'workflow_status': 'completed',
            'final_results': {
                'detailed_scores': detailed_scores,
                'recommendations': recommendations,
                'summary_report': summary_report,
                'top_score': top_score,
                'average_score': avg_score,
                'total_candidates': len(detailed_scores)
            }
        }
    
    def get_detailed_scoring_node(self):
        """Get the detailed scoring node for LangGraph"""
        return self.calculate_detailed_scores
    
    def get_recommendations_node(self):
        """Get the recommendations generation node for LangGraph"""
        return self.generate_recommendations
    
    def get_summary_report_node(self):
        """Get the summary report creation node for LangGraph"""
        return self.create_summary_report
    
    def get_validation_node(self):
        """Get the validation node for LangGraph"""
        return self.validate_scoring_results
