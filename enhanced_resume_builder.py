"""
Enhanced Resume Builder with Job Description Integration and LLM Assistance - FIXED VERSION
"""
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
import base64

import os
import json
import streamlit as st
from typing import Dict, List, Any, Optional
from datetime import datetime
import time
import google.generativeai as genai
from dataclasses import dataclass
import re

@dataclass
class JobAnalysis:
    """Structured job analysis data"""
    required_skills: List[str]
    preferred_skills: List[str]
    experience_requirements: str
    education_requirements: str
    key_responsibilities: List[str]
    company_culture: str
    industry: str
    role_level: str

@dataclass
class ResumeGuidance:
    """LLM-generated resume guidance"""
    suggested_summary: str
    skill_recommendations: List[str]
    experience_suggestions: List[str]
    keyword_optimization: List[str]
    formatting_tips: List[str]
    missing_elements: List[str]

def parse_skills_input(skills_input):
    """Parse and clean skills input"""
    if not skills_input:
        return []
    
    # Split by comma and clean each skill
    skills = []
    for skill in skills_input.split(','):
        cleaned = skill.strip()
        if cleaned:
            skills.append(cleaned)
    
    return skills

def normalize_skill(skill):
    """Normalize skill for comparison - FIXED VERSION"""
    if not skill:
        return ""
    
    # Convert to lowercase and strip whitespace
    normalized = skill.strip().lower()
    
    # Handle common variations
    skill_mappings = {
        'javascript': ['js', 'javascript', 'java script'],
        'python': ['python', 'python3', 'py'],
        'machine learning': ['ml', 'machine learning', 'machinelearning'],
        'artificial intelligence': ['ai', 'artificial intelligence'],
        'sql': ['sql', 'structured query language', 'mysql', 'postgresql'],
        'tensorflow': ['tensorflow', 'tensor flow', 'tf'],
        'pytorch': ['pytorch', 'torch'],
        'scikit-learn': ['sklearn', 'scikit-learn', 'scikit learn'],
        'data science': ['data science', 'datascience'],
        'deep learning': ['deep learning', 'deeplearning', 'dl'],
        'natural language processing': ['nlp', 'natural language processing'],
        'computer vision': ['cv', 'computer vision'],
        'aws': ['aws', 'amazon web services'],
        'docker': ['docker', 'containerization'],
        'kubernetes': ['kubernetes', 'k8s'],
        'react': ['react', 'reactjs', 'react.js'],
        'node': ['node', 'nodejs', 'node.js'],
        'git': ['git', 'version control'],
        'statistics': ['statistics', 'statistical analysis', 'stats']
    }
    
    # Check if the skill matches any mapping
    for canonical_skill, variations in skill_mappings.items():
        if normalized in variations:
            return canonical_skill
    
    # Remove common suffixes and prefixes
    normalized = re.sub(r'\b(programming|language|framework|library|tool|platform)\b', '', normalized).strip()
    normalized = re.sub(r'\s+', ' ', normalized)  # Replace multiple spaces with single space
    
    return normalized

def analyze_skill_alignment(user_skills, job_analysis):
    """Analyze and display skill alignment - COMPLETELY FIXED VERSION"""
    print("DEBUG: analyze_skill_alignment called")
    # Ensure we have lists to work with
    if not user_skills:
        user_skills = []
    if not job_analysis.required_skills:
        job_analysis.required_skills = []
    if not job_analysis.preferred_skills:
        job_analysis.preferred_skills = []
    
    # Normalize all skills for comparison
    user_skills_normalized = {normalize_skill(skill): skill for skill in user_skills if skill.strip()}
    required_skills_normalized = {normalize_skill(skill): skill for skill in job_analysis.required_skills if skill.strip()}
    preferred_skills_normalized = {normalize_skill(skill): skill for skill in job_analysis.preferred_skills if skill.strip()}
    
    # Find exact matches
    required_matches = set(user_skills_normalized.keys()) & set(required_skills_normalized.keys())
    preferred_matches = set(user_skills_normalized.keys()) & set(preferred_skills_normalized.keys())
    
    # Find partial matches (substring matching)
    def find_partial_matches(user_set, job_set):
        partial_matches = set()
        for user_skill in user_set:
            for job_skill in job_set:
                # Check if skills contain each other (for cases like "python" in "python programming")
                if (user_skill in job_skill or job_skill in user_skill) and user_skill not in required_matches and user_skill not in preferred_matches:
                    partial_matches.add(user_skill)
                    break
        return partial_matches
    
    # Add partial matches
    required_partial = find_partial_matches(user_skills_normalized.keys(), required_skills_normalized.keys())
    preferred_partial = find_partial_matches(user_skills_normalized.keys(), preferred_skills_normalized.keys())
    
    # Combine exact and partial matches
    all_required_matches = required_matches | required_partial
    all_preferred_matches = preferred_matches | preferred_partial
    
    # Calculate missing skills
    missing_required = set(required_skills_normalized.keys()) - set(user_skills_normalized.keys())
    missing_preferred = set(preferred_skills_normalized.keys()) - set(user_skills_normalized.keys())
    
    # Display results
    st.markdown("### 📊 Skill Analysis Summary")
    
    # Display metrics with actual counts
    # col1, col2, col3, col4 = st.columns(4)
    
    # total_required = len(required_skills_normalized)
    # total_preferred = len(preferred_skills_normalized)
    # matched_required = len(all_required_matches)
    # matched_preferred = len(all_preferred_matches)
    
    # with col1:
    #     st.metric("Required Skills Match", f"{matched_required}/{total_required}")
    
    # with col2:
    #     st.metric("Preferred Skills Match", f"{matched_preferred}/{total_preferred}")
    
    # with col3:
    #     st.metric("Missing Required", len(missing_required))
    
    # with col4:
    #     st.metric("Missing Preferred", len(missing_preferred))
    
    # Show status messages
    # if matched_required > 0:
    #     match_percentage = (matched_required / total_required) * 100 if total_required > 0 else 0
    #     st.success(f"✅ You match {matched_required} required skills! ({match_percentage:.1f}%)")
    # else:
    #     st.warning("⚠️ No required skills matched yet. Consider adding relevant skills.")
    
    # if matched_preferred > 0:
    #     st.info(f"👍 You also match {matched_preferred} preferred skills!")
    
    # Show detailed breakdown
    with st.expander("📋 View Detailed Skill Breakdown", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**✅ Your Matching Skills:**")
            
            if all_required_matches:
                st.markdown("*Required skills you have:*")
                for normalized_skill in sorted(all_required_matches):
                    original_skill = user_skills_normalized.get(normalized_skill, normalized_skill)
                    st.markdown(f"🎯 {original_skill}")
            
            if all_preferred_matches:
                st.markdown("*Preferred skills you have:*")
                for normalized_skill in sorted(all_preferred_matches):
                    original_skill = user_skills_normalized.get(normalized_skill, normalized_skill)
                    st.markdown(f"➕ {original_skill}")
            
            if not all_required_matches and not all_preferred_matches:
                st.info("Add skills to see matches here")
        
        with col2:
            st.markdown("**📝 Skills to Consider Adding:**")
            
            if missing_required:
                st.markdown("*High priority (Required):*")
                count = 0
                for normalized_skill in sorted(missing_required):
                    if count >= 5:  # Limit to 5
                        break
                    original_skill = required_skills_normalized.get(normalized_skill, normalized_skill)
                    st.markdown(f"🔴 {original_skill}")
                    count += 1
                if len(missing_required) > 5:
                    st.caption(f"... and {len(missing_required) - 5} more required skills")
            
            if missing_preferred:
                st.markdown("*Nice to have (Preferred):*")
                count = 0
                for normalized_skill in sorted(missing_preferred):
                    if count >= 5:  # Limit to 5
                        break
                    original_skill = preferred_skills_normalized.get(normalized_skill, normalized_skill)
                    st.markdown(f"🟡 {original_skill}")
                    count += 1
                if len(missing_preferred) > 5:
                    st.caption(f"... and {len(missing_preferred) - 5} more preferred skills")
    
    # Return results for use elsewhere
    return {
        'required_matches': matched_required,
        'preferred_matches': matched_preferred,
        'missing_required': len(missing_required),
        'missing_preferred': len(missing_preferred),
        'total_required': total_required,
        'total_preferred': total_preferred
    }

def generate_pdf_resume(resume_data, job_analysis=None):
    """Generate a professional PDF resume"""
    try:
        # Create a BytesIO buffer
        buffer = io.BytesIO()
        
        # Create the PDF document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            spaceAfter=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#2E3440')
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=6,
            spaceBefore=12,
            textColor=colors.HexColor('#5E81AC'),
            borderBottom=1,
            borderColor=colors.HexColor('#5E81AC')
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_JUSTIFY
        )
        
        contact_style = ParagraphStyle(
            'ContactStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            spaceAfter=12
        )
        
        # Story list to hold all elements
        story = []
        
        # Header with name
        if resume_data.get('name'):
            story.append(Paragraph(resume_data['name'], title_style))
        
        # Contact information
        contact_info = []
        if resume_data.get('email'):
            contact_info.append(resume_data['email'])
        if resume_data.get('phone'):
            contact_info.append(resume_data['phone'])
        if resume_data.get('location'):
            contact_info.append(resume_data['location'])
        if resume_data.get('linkedin'):
            contact_info.append(resume_data['linkedin'])
        
        if contact_info:
            contact_text = " | ".join(contact_info)
            story.append(Paragraph(contact_text, contact_style))
        
        story.append(Spacer(1, 12))
        
        # Professional Summary
        if resume_data.get('summary'):
            story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
            story.append(Paragraph(resume_data['summary'], normal_style))
            story.append(Spacer(1, 8))
        
        # Skills
        if resume_data.get('skills'):
            story.append(Paragraph("SKILLS", heading_style))
            skills_text = " • ".join(resume_data['skills'])
            story.append(Paragraph(skills_text, normal_style))
            story.append(Spacer(1, 8))
        
        # Professional Experience
        if resume_data.get('experience'):
            story.append(Paragraph("PROFESSIONAL EXPERIENCE", heading_style))
            
            for exp in resume_data['experience']:
                if exp.get('job_title') and exp.get('company'):
                    # Job title and company
                    job_header = f"<b>{exp['job_title']}</b> - {exp['company']}"
                    if exp.get('location'):
                        job_header += f" | {exp['location']}"
                    story.append(Paragraph(job_header, normal_style))
                    
                    # Dates
                    date_range = ""
                    if exp.get('start_date'):
                        if hasattr(exp['start_date'], 'strftime'):
                            date_range = exp['start_date'].strftime('%B %Y')
                        else:
                            date_range = str(exp['start_date'])
                    
                    if exp.get('end_date') and not exp.get('current'):
                        if hasattr(exp['end_date'], 'strftime'):
                            date_range += f" - {exp['end_date'].strftime('%B %Y')}"
                        else:
                            date_range += f" - {exp['end_date']}"
                    elif exp.get('current'):
                        date_range += " - Present"
                    
                    if date_range:
                        story.append(Paragraph(f"<i>{date_range}</i>", normal_style))
                    
                    # Description
                    if exp.get('description'):
                        # Clean up description and convert to bullet points if needed
                        desc = exp['description'].strip()
                        if not desc.startswith('•') and not desc.startswith('-'):
                            # Convert line breaks to bullet points
                            lines = desc.split('\n')
                            formatted_lines = []
                            for line in lines:
                                line = line.strip()
                                if line:
                                    if not line.startswith(('•', '-', '*')):
                                        formatted_lines.append(f"• {line}")
                                    else:
                                        formatted_lines.append(line)
                            desc = '<br/>'.join(formatted_lines)
                        else:
                            desc = desc.replace('\n', '<br/>')
                        
                        story.append(Paragraph(desc, normal_style))
                    
                    story.append(Spacer(1, 8))
        
        # Education
        if resume_data.get('education'):
            story.append(Paragraph("EDUCATION", heading_style))
            
            for edu in resume_data['education']:
                if edu.get('degree') and edu.get('school'):
                    edu_text = f"<b>{edu['degree']}</b> - {edu['school']}"
                    story.append(Paragraph(edu_text, normal_style))
                    
                    # Graduation date and GPA
                    edu_details = []
                    if edu.get('graduation_date'):
                        if hasattr(edu['graduation_date'], 'strftime'):
                            edu_details.append(edu['graduation_date'].strftime('%B %Y'))
                        else:
                            edu_details.append(str(edu['graduation_date']))
                    
                    if edu.get('gpa'):
                        edu_details.append(f"GPA: {edu['gpa']}")
                    
                    if edu_details:
                        story.append(Paragraph(f"<i>{' | '.join(edu_details)}</i>", normal_style))
                    
                    # Achievements
                    if edu.get('achievements'):
                        achievements = edu['achievements'].replace('\n', '<br/>')
                        story.append(Paragraph(achievements, normal_style))
                    
                    story.append(Spacer(1, 6))
        
        # Additional sections
        additional_sections = [
            ('CERTIFICATIONS', 'certifications'),
            ('PROJECTS', 'projects'),
        ]
        
        for section_title, section_key in additional_sections:
            if resume_data.get(section_key):
                story.append(Paragraph(section_title, heading_style))
                
                if isinstance(resume_data[section_key], list):
                    for item in resume_data[section_key]:
                        if item.strip():
                            if not item.strip().startswith(('•', '-', '*')):
                                story.append(Paragraph(f"• {item.strip()}", normal_style))
                            else:
                                story.append(Paragraph(item.strip(), normal_style))
                else:
                    # Handle string format
                    items = resume_data[section_key].split('\n')
                    for item in items:
                        if item.strip():
                            if not item.strip().startswith(('•', '-', '*')):
                                story.append(Paragraph(f"• {item.strip()}", normal_style))
                            else:
                                story.append(Paragraph(item.strip(), normal_style))
                
                story.append(Spacer(1, 6))
        
        # Languages and interests
        if resume_data.get('languages'):
            story.append(Paragraph("LANGUAGES", heading_style))
            story.append(Paragraph(resume_data['languages'], normal_style))
            story.append(Spacer(1, 6))
        
        if resume_data.get('interests'):
            story.append(Paragraph("INTERESTS", heading_style))
            interests_text = resume_data['interests'].replace('\n', '<br/>')
            story.append(Paragraph(interests_text, normal_style))
        
        # Build PDF
        doc.build(story)
        
        # Get the PDF data
        pdf_data = buffer.getvalue()
        buffer.close()
        
        return pdf_data
        
    except Exception as e:
        st.error(f"Error generating PDF: {str(e)}")
        return None

def create_resume_preview(resume_data, job_analysis):
    """Create a preview of the resume"""
    st.markdown("---")
    st.markdown("## 📄 Resume Preview")
    
    # Header
    st.markdown(f"### {resume_data.get('name', 'Your Name')}")
    
    contact_info = []
    if resume_data.get('email'):
        contact_info.append(resume_data['email'])
    if resume_data.get('phone'):
        contact_info.append(resume_data['phone'])
    if resume_data.get('location'):
        contact_info.append(resume_data['location'])
    if resume_data.get('linkedin'):
        contact_info.append(resume_data['linkedin'])
    
    if contact_info:
        st.markdown(" | ".join(contact_info))
    
    # Professional Summary
    if resume_data.get('summary'):
        st.markdown("#### Professional Summary")
        st.markdown(resume_data['summary'])
    
    # Skills
    if resume_data.get('skills'):
        st.markdown("#### Skills")
        
        # Highlight job-relevant skills
        if job_analysis and job_analysis.required_skills:
            required_skills_normalized = {normalize_skill(skill) for skill in job_analysis.required_skills}
            user_skills = resume_data['skills']
            
            skill_display = []
            for skill in user_skills:
                if normalize_skill(skill) in required_skills_normalized:
                    skill_display.append(f"**{skill}** ⭐")  # Highlight relevant skills
                else:
                    skill_display.append(skill)
            
            st.markdown(", ".join(skill_display))
        else:
            st.markdown(", ".join(resume_data['skills']))
    
    # Experience
    if resume_data.get('experience'):
        st.markdown("#### Professional Experience")
        
        for exp in resume_data['experience']:
            if exp.get('job_title') and exp.get('company'):
                st.markdown(f"**{exp['job_title']}** - {exp['company']}")
                
                date_range = ""
                if exp.get('start_date'):
                    if hasattr(exp['start_date'], 'strftime'):
                        date_range = exp['start_date'].strftime('%B %Y')
                    else:
                        date_range = str(exp['start_date'])
                
                if exp.get('end_date') and not exp.get('current'):
                    if hasattr(exp['end_date'], 'strftime'):
                        date_range += f" - {exp['end_date'].strftime('%B %Y')}"
                    else:
                        date_range += f" - {exp['end_date']}"
                elif exp.get('current'):
                    date_range += " - Present"
                
                if date_range:
                    st.markdown(f"*{date_range}*")
                
                if exp.get('description'):
                    st.markdown(exp['description'])
                
                st.markdown("")
    
    # Education
    if resume_data.get('education'):
        st.markdown("#### Education")
        
        for edu in resume_data['education']:
            if edu.get('degree') and edu.get('school'):
                st.markdown(f"**{edu['degree']}** - {edu['school']}")
                
                if edu.get('graduation_date'):
                    if hasattr(edu['graduation_date'], 'strftime'):
                        st.markdown(f"*{edu['graduation_date'].strftime('%B %Y')}*")
                    else:
                        st.markdown(f"*{edu['graduation_date']}*")
                
                if edu.get('gpa'):
                    st.markdown(f"GPA: {edu['gpa']}")

def save_resume_data(resume_data, job_analysis):
    """Save resume data as JSON"""
    try:
        # Prepare data for JSON serialization
        save_data = {
            'resume_data': resume_data.copy(),
            'job_analysis': {
                'required_skills': job_analysis.required_skills,
                'preferred_skills': job_analysis.preferred_skills,
                'experience_requirements': job_analysis.experience_requirements,
                'education_requirements': job_analysis.education_requirements,
                'key_responsibilities': job_analysis.key_responsibilities,
                'company_culture': job_analysis.company_culture,
                'industry': job_analysis.industry,
                'role_level': job_analysis.role_level
            } if job_analysis else {},
            'creation_date': datetime.now().isoformat()
        }
        
        # Convert dates to strings for JSON serialization
        for exp in save_data['resume_data'].get('experience', []):
            if exp.get('start_date') and hasattr(exp['start_date'], 'isoformat'):
                exp['start_date'] = exp['start_date'].isoformat()
            if exp.get('end_date') and hasattr(exp['end_date'], 'isoformat'):
                exp['end_date'] = exp['end_date'].isoformat()
        
        for edu in save_data['resume_data'].get('education', []):
            if edu.get('graduation_date') and hasattr(edu['graduation_date'], 'isoformat'):
                edu['graduation_date'] = edu['graduation_date'].isoformat()
        
        # Create download link
        json_str = json.dumps(save_data, indent=2)
        b64 = base64.b64encode(json_str.encode()).decode()
        filename = f"{resume_data.get('name', 'resume').replace(' ', '_')}_data.json"
        
        href = f'<a href="data:file/json;base64,{b64}" download="{filename}">💾 Download Resume Data</a>'
        st.markdown(href, unsafe_allow_html=True)
        
        st.success("✅ Resume data prepared for download!")
        
    except Exception as e:
        st.error(f"❌ Error saving resume data: {str(e)}")

def show_detailed_analysis(resume_data, job_analysis):
    """Show detailed resume analysis - CLEAN VERSION"""
    st.markdown("---")
    st.markdown("## 📊 Detailed Resume Analysis")
    
    # Skills analysis with fixed logic
    if resume_data.get('skills') and job_analysis:
        # Use the fixed skill alignment function
        alignment_results = analyze_skill_alignment(resume_data['skills'], job_analysis)
        
        # Resume completeness check
        st.markdown("### 📋 Resume Completeness")
        
        completeness_items = []
        if resume_data.get('name'):
            completeness_items.append("✅ Name")
        if resume_data.get('summary'):
            completeness_items.append("✅ Professional Summary")
        if resume_data.get('skills'):
            completeness_items.append("✅ Skills")
        if resume_data.get('experience'):
            completeness_items.append("✅ Work Experience")
        if resume_data.get('education'):
            completeness_items.append("✅ Education")
        
        optional_items = []
        if resume_data.get('certifications'):
            optional_items.append("✅ Certifications")
        if resume_data.get('projects'):
            optional_items.append("✅ Projects")
        if resume_data.get('languages'):
            optional_items.append("✅ Languages")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Core Sections:**")
            for item in completeness_items:
                st.markdown(item)
        
        with col2:
            st.markdown("**Optional Sections:**")
            for item in optional_items:
                st.markdown(item)
            if not optional_items:
                st.info("Consider adding certifications or projects")
        
        # Keyword density analysis
        if resume_data.get('summary') or resume_data.get('experience'):
            st.markdown("### 🔍 Keyword Analysis")
            
            # Combine all text content
            all_text = ""
            if resume_data.get('summary'):
                all_text += resume_data['summary'] + " "
            
            for exp in resume_data.get('experience', []):
                if exp.get('description'):
                    all_text += exp['description'] + " "
            
            all_text_lower = all_text.lower()
            
            # Check for job-relevant keywords
            keyword_matches = []
            for skill in job_analysis.required_skills[:10]:  # Check top 10 required skills
                if skill.lower() in all_text_lower:
                    keyword_matches.append(skill)
            
            if keyword_matches:
                st.success(f"Found {len(keyword_matches)} job-relevant keywords in your resume")
                st.markdown("**Keywords found:** " + ", ".join(keyword_matches))
            else:
                st.warning("Consider adding more job-specific keywords to your resume content")

def create_resume_actions(resume_data, job_analysis):
    """Create action buttons for the completed resume with PDF download"""
    st.markdown("### 🎬 Resume Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("👁️ Preview Resume", type="primary", use_container_width=True):
            create_resume_preview(resume_data, job_analysis)
    
    with col2:
        if st.button("📄 Download PDF", use_container_width=True):
            try:
                with st.spinner("🔄 Generating PDF..."):
                    pdf_data = generate_pdf_resume(resume_data, job_analysis)
                    
                    if pdf_data:
                        # Create download link
                        b64_pdf = base64.b64encode(pdf_data).decode()
                        filename = f"{resume_data.get('name', 'resume').replace(' ', '_')}_resume.pdf"
                        
                        href = f'<a href="data:application/pdf;base64,{b64_pdf}" download="{filename}">📥 Click to Download PDF</a>'
                        st.markdown(href, unsafe_allow_html=True)
                        st.success("✅ PDF generated successfully!")
                    else:
                        st.error("❌ Failed to generate PDF")
                        
            except ImportError:
                st.error("❌ PDF generation requires reportlab. Install with: pip install reportlab")
            except Exception as e:
                st.error(f"❌ PDF generation failed: {str(e)}")
    
    with col3:
        if st.button("💾 Save Data", use_container_width=True):
            save_resume_data(resume_data, job_analysis)
    
    with col4:
        if st.button("📊 Analysis", use_container_width=True):
            show_detailed_analysis(resume_data, job_analysis)

class LLMResumeAssistant:
    """LLM-powered resume building assistant"""
    
    def __init__(self):
        self.model = None
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the LLM model"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-2.0-flash')
            except Exception as e:
                st.error(f"Failed to initialize LLM: {str(e)}")
    
    def analyze_job_description(self, job_description: str) -> JobAnalysis:
        """Analyze job description and extract key requirements"""
        if not self.model:
            return self._fallback_job_analysis(job_description)
        
        prompt = f"""
        Analyze the following job description and extract ONLY the most important information. 
        Keep lists SHORT and focused on the most critical items only.
        
        Job Description:
        {job_description}
        
        Please provide a structured analysis in the following format (LIMIT each list to maximum items shown):
        
        REQUIRED_SKILLS: List ONLY the top 5-8 most essential technical and soft skills
        PREFERRED_SKILLS: List ONLY the top 5-6 nice-to-have skills  
        EXPERIENCE_REQUIREMENTS: Summarize years and type of experience needed (1-2 sentences)
        EDUCATION_REQUIREMENTS: Educational background required (1-2 sentences)
        KEY_RESPONSIBILITIES: List ONLY the top 4-6 main duties and responsibilities
        COMPANY_CULTURE: Company values and culture insights (1-2 sentences)
        INDUSTRY: Industry sector (1-3 words)
        ROLE_LEVEL: Entry/Mid/Senior level (1-2 words)
        
        Focus on quality over quantity. Extract only the most important and relevant items.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_job_analysis(response.text)
        except Exception as e:
            st.error(f"Error analyzing job description: {str(e)}")
            return self._fallback_job_analysis(job_description)
    
    def _parse_job_analysis(self, llm_response: str) -> JobAnalysis:
        """Parse LLM response into JobAnalysis structure"""
        try:
            # Extract sections using regex
            required_skills = self._extract_section(llm_response, "REQUIRED_SKILLS")
            preferred_skills = self._extract_section(llm_response, "PREFERRED_SKILLS")
            experience_req = self._extract_section(llm_response, "EXPERIENCE_REQUIREMENTS", as_list=False)
            education_req = self._extract_section(llm_response, "EDUCATION_REQUIREMENTS", as_list=False)
            responsibilities = self._extract_section(llm_response, "KEY_RESPONSIBILITIES")
            company_culture = self._extract_section(llm_response, "COMPANY_CULTURE", as_list=False)
            industry = self._extract_section(llm_response, "INDUSTRY", as_list=False)
            role_level = self._extract_section(llm_response, "ROLE_LEVEL", as_list=False)
            
            return JobAnalysis(
                required_skills=required_skills,
                preferred_skills=preferred_skills,
                experience_requirements=experience_req,
                education_requirements=education_req,
                key_responsibilities=responsibilities,
                company_culture=company_culture,
                industry=industry,
                role_level=role_level
            )
        except Exception as e:
            st.error(f"Error parsing job analysis: {str(e)}")
            return self._fallback_job_analysis("")
    
    def _extract_section(self, text: str, section_name: str, as_list: bool = True) -> List[str] | str:
        """Extract a specific section from LLM response with limits"""
        pattern = rf"{section_name}:(.*?)(?=\n[A-Z_]+:|$)"
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        
        if match:
            content = match.group(1).strip()
            if as_list:
                # Split by bullet points, commas, or new lines
                items = re.split(r'[•\-*\n,]', content)
                clean_items = []
                
                for item in items:
                    item = item.strip()
                    if item and len(item) > 2:  # Filter out very short items
                        # Remove common prefixes and clean up
                        item = re.sub(r'^(and|or|including|such as|like)\s+', '', item, flags=re.IGNORECASE)
                        item = item.strip(' .,;-')
                        
                        if item and len(item) <= 50:  # Reasonable length limit
                            clean_items.append(item)
                
                # Apply limits based on section type
                if section_name in ['REQUIRED_SKILLS', 'PREFERRED_SKILLS']:
                    return clean_items[:8]  # Max 8 skills
                elif section_name == 'KEY_RESPONSIBILITIES':
                    return clean_items[:6]  # Max 6 responsibilities
                else:
                    return clean_items[:10]  # General limit
            else:
                return content
        
        return [] if as_list else ""
    
    def _fallback_job_analysis(self, job_description: str) -> JobAnalysis:
        """Fallback analysis when LLM is not available"""
        # Simple keyword extraction
        common_skills = ['python', 'javascript', 'sql', 'react', 'aws', 'docker', 'kubernetes', 'machine learning']
        found_skills = [skill for skill in common_skills if skill.lower() in job_description.lower()]
        
        return JobAnalysis(
            required_skills=found_skills,
            preferred_skills=[],
            experience_requirements="Experience requirements not analyzed",
            education_requirements="Education requirements not analyzed",
            key_responsibilities=[],
            company_culture="Company culture not analyzed",
            industry="Not specified",
            role_level="Not specified"
        )
    
    def generate_resume_guidance(self, job_analysis: JobAnalysis, user_input: Dict[str, Any]) -> ResumeGuidance:
        """Generate personalized resume guidance based on job analysis and user input"""
        if not self.model:
            return self._fallback_guidance()
        
        prompt = f"""
        Based on the job analysis and user input, provide resume building guidance:
        
        JOB REQUIREMENTS:
        - Required Skills: {', '.join(job_analysis.required_skills)}
        - Experience: {job_analysis.experience_requirements}
        - Education: {job_analysis.education_requirements}
        - Key Responsibilities: {', '.join(job_analysis.key_responsibilities)}
        - Industry: {job_analysis.industry}
        - Role Level: {job_analysis.role_level}
        
        USER INPUT:
        - Name: {user_input.get('name', 'Not provided')}
        - Current Skills: {', '.join(user_input.get('skills', []))}
        - Experience: {len(user_input.get('experience', []))} positions
        - Education: {len(user_input.get('education', []))} entries
        
        Please provide guidance in the following format:
        
        SUGGESTED_SUMMARY: Write a professional summary tailored to this job
        SKILL_RECOMMENDATIONS: Suggest skills to add or emphasize
        EXPERIENCE_SUGGESTIONS: How to present experience for this role
        KEYWORD_OPTIMIZATION: Important keywords to include
        FORMATTING_TIPS: Resume formatting recommendations
        MISSING_ELEMENTS: What's missing from the current resume
        
        Make recommendations specific and actionable.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_resume_guidance(response.text)
        except Exception as e:
            st.error(f"Error generating resume guidance: {str(e)}")
            return self._fallback_guidance()
    
    def _parse_resume_guidance(self, llm_response: str) -> ResumeGuidance:
        """Parse LLM response into ResumeGuidance structure"""
        try:
            suggested_summary = self._extract_section(llm_response, "SUGGESTED_SUMMARY", as_list=False)
            skill_recommendations = self._extract_section(llm_response, "SKILL_RECOMMENDATIONS")
            experience_suggestions = self._extract_section(llm_response, "EXPERIENCE_SUGGESTIONS")
            keyword_optimization = self._extract_section(llm_response, "KEYWORD_OPTIMIZATION")
            formatting_tips = self._extract_section(llm_response, "FORMATTING_TIPS")
            missing_elements = self._extract_section(llm_response, "MISSING_ELEMENTS")
            
            return ResumeGuidance(
                suggested_summary=suggested_summary,
                skill_recommendations=skill_recommendations,
                experience_suggestions=experience_suggestions,
                keyword_optimization=keyword_optimization,
                formatting_tips=formatting_tips,
                missing_elements=missing_elements
            )
        except Exception as e:
            st.error(f"Error parsing resume guidance: {str(e)}")
            return self._fallback_guidance()
    
    def _fallback_guidance(self) -> ResumeGuidance:
        """Fallback guidance when LLM is not available"""
        return ResumeGuidance(
            suggested_summary="Please write a professional summary highlighting your key strengths.",
            skill_recommendations=["Focus on relevant technical skills", "Include soft skills"],
            experience_suggestions=["Use action verbs", "Quantify achievements"],
            keyword_optimization=["Include job-specific keywords", "Use industry terminology"],
            formatting_tips=["Keep it concise", "Use consistent formatting"],
            missing_elements=["LLM analysis not available"]
        )
    
    def optimize_resume_section(self, section_type: str, current_content: str, job_analysis: JobAnalysis) -> str:
        """Optimize a specific resume section for the job"""
        if not self.model:
            return current_content
        
        prompt = f"""
        Optimize the following resume {section_type} for this job:
        
        CURRENT {section_type.upper()}:
        {current_content}
        
        JOB REQUIREMENTS:
        - Required Skills: {', '.join(job_analysis.required_skills)}
        - Key Responsibilities: {', '.join(job_analysis.key_responsibilities)}
        - Industry: {job_analysis.industry}
        
        Please provide an optimized version that:
        1. Aligns with job requirements
        2. Includes relevant keywords
        3. Highlights matching qualifications
        4. Maintains professional tone
        
        Return only the optimized content.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            st.error(f"Error optimizing {section_type}: {str(e)}")
            return current_content

class EnhancedResumeBuilder:
    """Enhanced resume builder with JD integration and LLM assistance"""
    
    def __init__(self):
        self.llm_assistant = LLMResumeAssistant()
        self.job_analysis = None
    
    def create_jd_integrated_form(self) -> Dict[str, Any]:
        """Create resume form with job description integration"""
        st.markdown("### 🎯 Job-Targeted Resume Builder")
        st.markdown("Build a resume that perfectly aligns with your target job!")
        
        # Job Description Input Section
        with st.expander("📋 Step 1: Job Description Analysis", expanded=True):
            st.markdown("**Paste the job description you're targeting:**")
            
            job_description = st.text_area(
                "Job Description",
                height=200,
                placeholder="Paste the complete job description here...",
                help="The more detailed the job description, the better the AI can help tailor your resume"
            )
            
            col1, col2 = st.columns([1, 3])
            with col1:
                analyze_button = st.button("🔍 Analyze Job", type="primary")
            
            if analyze_button and job_description.strip():
                with st.spinner("🤖 Analyzing job requirements..."):
                    self.job_analysis = self.llm_assistant.analyze_job_description(job_description)
                    st.session_state['job_analysis'] = self.job_analysis
                    st.success("✅ Job analysis completed!")
                    st.rerun()
            
            # Display job analysis if available
            if 'job_analysis' in st.session_state:
                self.job_analysis = st.session_state['job_analysis']
                self._display_job_analysis()
        
        # Resume Building Section
        if self.job_analysis:
            return self._create_guided_resume_form()
        else:
            st.info("👆 Please analyze a job description first to get personalized guidance!")
            return {}
    
    def _display_job_analysis(self):
        """Display the analyzed job requirements"""
        st.markdown("#### 📊 Job Analysis Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🎯 Required Skills:**")
            if self.job_analysis.required_skills:
                skills_to_show = min(5, len(self.job_analysis.required_skills))
                for skill in self.job_analysis.required_skills[:skills_to_show]:
                    st.markdown(f"• {skill}")
                if len(self.job_analysis.required_skills) > skills_to_show:
                    remaining = len(self.job_analysis.required_skills) - skills_to_show
                    st.markdown(f"• ... and {remaining} more")
            else:
                st.markdown("• No specific skills identified")
            
            st.markdown("**📈 Role Level:**")
            st.markdown(f"• {self.job_analysis.role_level}")
        
        with col2:
            st.markdown("**💼 Key Responsibilities:**")
            if self.job_analysis.key_responsibilities:
                resp_to_show = min(3, len(self.job_analysis.key_responsibilities))
                for resp in self.job_analysis.key_responsibilities[:resp_to_show]:
                    # Truncate long responsibilities
                    display_resp = resp[:60] + "..." if len(resp) > 60 else resp
                    st.markdown(f"• {display_resp}")
                if len(self.job_analysis.key_responsibilities) > resp_to_show:
                    remaining = len(self.job_analysis.key_responsibilities) - resp_to_show
                    st.markdown(f"• ... and {remaining} more")
            else:
                st.markdown("• No specific responsibilities identified")
            
            st.markdown("**🏢 Industry:**")
            st.markdown(f"• {self.job_analysis.industry}")
        
        # Show summary stats
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Required Skills", len(self.job_analysis.required_skills))
        with col2:
            st.metric("Preferred Skills", len(self.job_analysis.preferred_skills))
        with col3:
            st.metric("Key Responsibilities", len(self.job_analysis.key_responsibilities))
        with col4:
            # Show role level as text, not metric
            st.markdown("**Role Level**")
            st.markdown(f"⭐ {self.job_analysis.role_level}")
    
    def _create_guided_resume_form(self) -> Dict[str, Any]:
        """Create the guided resume building form"""
        st.markdown("### 📝 Step 2: Build Your Targeted Resume")
        
        resume_data = {}
        
        # Personal Details with guidance
        with st.expander("👤 Personal Details", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                resume_data['name'] = st.text_input("Full Name *", placeholder="John Doe")
                resume_data['email'] = st.text_input("Email *", placeholder="john.doe@email.com")
                resume_data['phone'] = st.text_input("Phone", placeholder="+1 (555) 123-4567")
            
            with col2:
                resume_data['location'] = st.text_input("Location", placeholder="City, State")
                resume_data['linkedin'] = st.text_input("LinkedIn URL", placeholder="linkedin.com/in/johndoe")
                resume_data['website'] = st.text_input("Website/Portfolio", placeholder="johndoe.com")
        
        # Professional Summary with AI assistance
        with st.expander("📋 Professional Summary (AI-Assisted)", expanded=True):
            st.markdown("**💡 AI Tip:** Your summary should highlight skills and experience relevant to this specific job.")
            
            # Get AI guidance for summary
            if st.button("🤖 Get AI Summary Suggestions"):
                with st.spinner("Generating personalized summary suggestions..."):
                    # Collect current user data for context
                    user_context = {
                        'name': resume_data.get('name', ''),
                        'skills': [],  # Will be filled as user progresses
                        'experience': [],
                        'education': []
                    }
                    guidance = self.llm_assistant.generate_resume_guidance(self.job_analysis, user_context)
                    st.session_state['summary_suggestion'] = guidance.suggested_summary
                    st.rerun()
            
            # Display AI suggestion if available
            if 'summary_suggestion' in st.session_state:
                st.markdown("**🤖 AI Suggestion:**")
                st.info(st.session_state['summary_suggestion'])
                
                if st.button("📋 Use This Summary"):
                    resume_data['summary'] = st.session_state['summary_suggestion']
                    st.session_state['auto_summary'] = st.session_state['summary_suggestion']
            
            # Manual input with optimization option
            current_summary = st.session_state.get('auto_summary', '')
            resume_data['summary'] = st.text_area(
                "Professional Summary *",
                value=current_summary,
                placeholder="Write your professional summary or use AI suggestions above...",
                height=120,
                help="Highlight your most relevant experience and skills for this job"
            )
            
            # Optimize existing summary
            if resume_data['summary'] and st.button("✨ Optimize for This Job"):
                with st.spinner("Optimizing summary for job alignment..."):
                    optimized = self.llm_assistant.optimize_resume_section(
                        "summary", resume_data['summary'], self.job_analysis
                    )
                    st.session_state['auto_summary'] = optimized
                    st.rerun()
        
        # Skills with job alignment
        with st.expander("🔧 Skills (Job-Aligned)", expanded=True):
            # Show required vs preferred skills
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**🎯 Required for This Job:**")
                for skill in self.job_analysis.required_skills[:8]:
                    st.markdown(f"• {skill}")
            
            with col2:
                st.markdown("**➕ Preferred Skills:**")
                for skill in self.job_analysis.preferred_skills[:8]:
                    st.markdown(f"• {skill}")
            
            # Skills input with suggestions
            skills_input = st.text_area(
                "Your Skills (comma-separated)",
                placeholder="Python, JavaScript, React, SQL, AWS, Project Management...",
                height=100,
                help="Include both technical and soft skills. Focus on those required for the job."
            )
            
            if skills_input:
                user_skills = [skill.strip() for skill in skills_input.split(',') if skill.strip()]
                resume_data['skills'] = user_skills
                
                # Skill alignment analysis
                if st.button("📊 Analyze Skill Alignment"):
                    analyze_skill_alignment(user_skills, self.job_analysis)
        
        # Experience with optimization
        with st.expander("💼 Work Experience (Optimized)", expanded=True):
            num_experiences = st.number_input("Number of work experiences", min_value=1, max_value=10, value=1)
            resume_data['experience'] = []
            
            for i in range(num_experiences):
                st.markdown(f"#### Experience {i+1}")
                exp = {}
                
                col1, col2 = st.columns(2)
                with col1:
                    exp['job_title'] = st.text_input(f"Job Title {i+1} *", key=f"title_{i}")
                    exp['company'] = st.text_input(f"Company {i+1} *", key=f"company_{i}")
                
                with col2:
                    exp['start_date'] = st.date_input(f"Start Date {i+1}", key=f"start_{i}")
                    exp['end_date'] = st.date_input(f"End Date {i+1}", key=f"end_{i}")
                    exp['current'] = st.checkbox(f"Current Position {i+1}", key=f"current_{i}")
                
                exp['location'] = st.text_input(f"Location {i+1}", key=f"location_{i}")
                
                # Experience description with AI help
                exp['description'] = st.text_area(
                    f"Job Description {i+1} *",
                    placeholder="• Developed and maintained web applications\n• Led team of 5 developers\n• Improved performance by 40%",
                    height=120,
                    key=f"desc_{i}",
                    help="Use bullet points and quantify achievements when possible"
                )
                
                # Optimize experience description
                if exp['description'] and st.button(f"✨ Optimize Experience {i+1} for Job", key=f"opt_exp_{i}"):
                    with st.spinner(f"Optimizing experience {i+1}..."):
                        optimized = self.llm_assistant.optimize_resume_section(
                            "experience", exp['description'], self.job_analysis
                        )
                        st.info(f"**Optimized version:**\n{optimized}")
                        if st.button(f"Use Optimized Version {i+1}", key=f"use_opt_{i}"):
                            exp['description'] = optimized
                
                resume_data['experience'].append(exp)
        
        # Education section
        with st.expander("🎓 Education", expanded=True):
            num_education = st.number_input("Number of education entries", min_value=1, max_value=5, value=1)
            resume_data['education'] = []
            
            for i in range(num_education):
                edu = {}
                col1, col2 = st.columns(2)
                
                with col1:
                    edu['degree'] = st.text_input(f"Degree {i+1} *", key=f"degree_{i}")
                    edu['school'] = st.text_input(f"School {i+1} *", key=f"school_{i}")
                
                with col2:
                    edu['graduation_date'] = st.date_input(f"Graduation Date {i+1}", key=f"grad_{i}")
                    edu['gpa'] = st.text_input(f"GPA {i+1}", key=f"gpa_{i}")
                
                resume_data['education'].append(edu)
        
        # Additional sections
        with st.expander("📜 Additional Sections (Optional)", expanded=False):
            resume_data['certifications'] = st.text_area(
                "Certifications",
                placeholder="• AWS Certified Solutions Architect\n• PMP Certification",
                help="List your relevant certifications"
            )
            
            resume_data['projects'] = st.text_area(
                "Projects",
                placeholder="• E-commerce Platform - Built using React and Node.js\n• Data Analysis Dashboard - Python and Tableau",
                help="List your relevant projects"
            )
            
            resume_data['languages'] = st.text_input(
                "Languages",
                placeholder="English (Native), Spanish (Fluent), French (Basic)"
            )
            
            resume_data['interests'] = st.text_area(
                "Interests",
                placeholder="Technology trends, Open source contribution, Machine learning",
                help="Optional: Add relevant interests"
            )
        
        # Final optimization and preview
        if resume_data.get('name') and resume_data.get('summary'):
            st.markdown("### 🎯 Resume Optimization Score")
            self._show_optimization_score(resume_data)
            
            # Resume Actions
            st.markdown("---")
            create_resume_actions(resume_data, self.job_analysis)
        
        return resume_data
    
    def _show_optimization_score(self, resume_data: Dict[str, Any]):
        """Show overall resume optimization score"""
        score = 0
        factors = {}
        
        # Check various optimization factors
        # Summary optimization
        if resume_data.get('summary'):
            summary_keywords = sum(1 for skill in self.job_analysis.required_skills 
                                 if skill.lower() in resume_data['summary'].lower())
            factors['Summary Keywords'] = min(summary_keywords * 10, 30)
        
        # Skills alignment
        if resume_data.get('skills'):
            user_skills_normalized = {normalize_skill(skill) for skill in resume_data['skills']}
            required_skills_normalized = {normalize_skill(skill) for skill in self.job_analysis.required_skills}
            alignment = len(user_skills_normalized.intersection(required_skills_normalized)) / max(len(required_skills_normalized), 1)
            factors['Skill Alignment'] = alignment * 40
        
        # Experience relevance
        if resume_data.get('experience'):
            exp_text = ' '.join([exp.get('description', '') for exp in resume_data['experience']])
            exp_keywords = sum(1 for resp in self.job_analysis.key_responsibilities 
                             if any(word in exp_text.lower() for word in resp.lower().split()[:3]))
            factors['Experience Relevance'] = min(exp_keywords * 5, 30)
        
        total_score = sum(factors.values())
        
        # Display score breakdown
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.metric("Optimization Score", f"{total_score:.0f}/100")
            
            # Color-coded progress bar
            if total_score >= 80:
                st.success("Excellent alignment! 🎯")
            elif total_score >= 60:
                st.warning("Good alignment, room for improvement ⚡")
            else:
                st.error("Needs more optimization 🔧")
        
        with col2:
            st.markdown("**Score Breakdown:**")
            for factor, score in factors.items():
                st.progress(score / 40)  # Normalize to max component score
                st.caption(f"{factor}: {score:.0f} points")

# Integration function for the main app
def create_enhanced_resume_builder_tab():
    """Create the enhanced resume builder tab with JD integration"""
    builder = EnhancedResumeBuilder()
    
    st.markdown("## 🤖 AI-Powered Resume Builder")
    st.markdown("Build resumes that perfectly match your target job using AI assistance!")
    
    # Builder mode selection
    builder_mode = st.radio(
        "Choose your approach:",
        ["🎯 Job-Targeted Resume", "📋 Template-Based", "📁 Import & Optimize"],
        horizontal=True
    )
    
    if builder_mode == "🎯 Job-Targeted Resume":
        # Main JD-integrated form
        resume_data = builder.create_jd_integrated_form()
        
    elif builder_mode == "📋 Template-Based":
        st.info("📋 **Template-Based Building**")
        st.markdown("Choose from pre-designed resume templates and customize them:")
        
        template_choice = st.selectbox(
            "Select Template",
            ["Modern Professional", "Classic Executive", "Creative Designer", "Technical Developer"]
        )
        
        st.info(f"Building with {template_choice} template - Feature coming soon!")
    
    else:  # Import & Optimize
        st.info("📁 **Import & Optimize Existing Resume**")
        st.markdown("Upload your existing resume and optimize it for a specific job:")
        
        uploaded_file = st.file_uploader(
            "Upload Resume",
            type=['pdf', 'docx', 'txt'],
            help="Upload your existing resume to optimize it"
        )
        
        if uploaded_file:
            st.success("Resume uploaded! Optimization features coming soon.")

# Usage example for integration into main app:
"""
In your main app's tab5 (Resume Builder tab), replace the existing content with:

with tab5:
    create_enhanced_resume_builder_tab()
"""

