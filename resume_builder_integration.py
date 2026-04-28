# Fixed version of the enhanced resume builder with working PDF download and removed detailed analysis

import streamlit as st
import json
import io

from datetime import datetime
from .enhanced_resume_builder import (
        LLMResumeAssistant,
        EnhancedResumeBuilder,
        create_enhanced_resume_builder_tab,
        JobAnalysis,
        ResumeGuidance
    )
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
    from reportlab.lib import colors
    from reportlab.lib.colors import HexColor
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


class PDFResumeGenerator:
    """Enhanced PDF resume generator with professional styling and job optimization"""
    
    def __init__(self):
        self.styles = self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Create custom styles for professional resume formatting"""
        if not PDF_AVAILABLE:
            return {}
        
        base_styles = getSampleStyleSheet()
        
        custom_styles = {
            'title': ParagraphStyle(
                'ResumeTitle',
                parent=base_styles['Heading1'],
                fontSize=24,
                spaceAfter=6,
                spaceBefore=0,
                alignment=TA_CENTER,
                textColor=HexColor('#2C3E50'),
                fontName='Helvetica-Bold'
            ),
            
            'contact': ParagraphStyle(
                'ContactInfo',
                parent=base_styles['Normal'],
                fontSize=10,
                alignment=TA_CENTER,
                spaceAfter=16,
                textColor=HexColor('#34495E')
            ),
            
            'section_heading': ParagraphStyle(
                'SectionHeading',
                parent=base_styles['Heading2'],
                fontSize=14,
                spaceAfter=8,
                spaceBefore=16,
                textColor=HexColor('#2980B9'),
                fontName='Helvetica-Bold',
                borderWidth=1,
                borderColor=HexColor('#2980B9'),
                borderPadding=(0, 0, 2, 0)
            ),
            
            'job_title': ParagraphStyle(
                'JobTitle',
                parent=base_styles['Normal'],
                fontSize=12,
                spaceAfter=2,
                fontName='Helvetica-Bold',
                textColor=HexColor('#2C3E50')
            ),
            
            'job_details': ParagraphStyle(
                'JobDetails',
                parent=base_styles['Normal'],
                fontSize=10,
                spaceAfter=4,
                textColor=HexColor('#7F8C8D'),
                fontName='Helvetica-Oblique'
            ),
            
            'body_text': ParagraphStyle(
                'BodyText',
                parent=base_styles['Normal'],
                fontSize=10,
                spaceAfter=6,
                alignment=TA_JUSTIFY,
                textColor=HexColor('#2C3E50'),
                leftIndent=0,
                bulletIndent=10
            ),
            
            'skills': ParagraphStyle(
                'Skills',
                parent=base_styles['Normal'],
                fontSize=10,
                spaceAfter=8,
                textColor=HexColor('#2C3E50')
            ),
            
            'education': ParagraphStyle(
                'Education',
                parent=base_styles['Normal'],
                fontSize=11,
                spaceAfter=4,
                fontName='Helvetica-Bold'
            )
        }
        
        return custom_styles
    
    def generate_pdf_resume(self, resume_data, job_analysis=None, template_style='professional'):
        """
        Generate a professional PDF resume
        
        Args:
            resume_data: Dictionary containing resume information
            job_analysis: Optional job analysis for highlighting relevant skills
            template_style: Style template ('professional', 'modern', 'compact')
        
        Returns:
            bytes: PDF data or None if generation fails
        """
        if not PDF_AVAILABLE:
            st.error("❌ PDF generation requires reportlab. Install with: pip install reportlab")
            return None
        
        try:
            buffer = io.BytesIO()
            
            # Configure document based on template style
            doc_config = self._get_document_config(template_style)
            doc = SimpleDocTemplate(buffer, **doc_config)
            
            # Build the resume content
            story = self._build_resume_story(resume_data, job_analysis, template_style)
            
            # Generate PDF
            doc.build(story)
            pdf_data = buffer.getvalue()
            buffer.close()
            
            return pdf_data
            
        except Exception as e:
            st.error(f"❌ Error generating PDF: {str(e)}")
            return None
    
    def _get_document_config(self, template_style):
        """Get document configuration based on template style"""
        configs = {
            'professional': {
                'pagesize': A4,
                'rightMargin': 0.75 * inch,
                'leftMargin': 0.75 * inch,
                'topMargin': 0.75 * inch,
                'bottomMargin': 0.75 * inch
            },
            'modern': {
                'pagesize': A4,
                'rightMargin': 0.5 * inch,
                'leftMargin': 0.5 * inch,
                'topMargin': 0.5 * inch,
                'bottomMargin': 0.5 * inch
            },
            'compact': {
                'pagesize': A4,
                'rightMargin': 0.6 * inch,
                'leftMargin': 0.6 * inch,
                'topMargin': 0.6 * inch,
                'bottomMargin': 0.6 * inch
            }
        }
        return configs.get(template_style, configs['professional'])
    
    def _build_resume_story(self, resume_data, job_analysis, template_style):
        """Build the complete resume story for PDF generation"""
        story = []
        
        # Header section
        story.extend(self._create_header_section(resume_data))
        
        # Professional summary
        if resume_data.get('summary'):
            story.extend(self._create_summary_section(resume_data, job_analysis))
        
        # Skills section
        if resume_data.get('skills'):
            story.extend(self._create_skills_section(resume_data, job_analysis))
        
        # Professional experience
        if resume_data.get('experience'):
            story.extend(self._create_experience_section(resume_data, job_analysis))
        
        # Education
        if resume_data.get('education'):
            story.extend(self._create_education_section(resume_data))
        
        # Additional sections
        story.extend(self._create_additional_sections(resume_data))
        
        return story
    
    def _create_header_section(self, resume_data):
        """Create the header section with name and contact info"""
        story = []
        
        # Name
        if resume_data.get('name'):
            story.append(Paragraph(resume_data['name'].upper(), self.styles['title']))
        
        # Contact information
        contact_parts = []
        contact_fields = ['email', 'phone', 'location', 'linkedin', 'website']
        
        for field in contact_fields:
            if resume_data.get(field):
                value = resume_data[field]
                # Format links
                if field in ['email', 'linkedin', 'website']:
                    if field == 'email' and '@' in value:
                        value = f'<link href="mailto:{value}">{value}</link>'
                    elif field in ['linkedin', 'website'] and not value.startswith('http'):
                        display_value = value.replace('https://', '').replace('http://', '')
                        value = f'<link href="https://{value}">{display_value}</link>'
                contact_parts.append(value)
        
        if contact_parts:
            contact_text = " | ".join(contact_parts)
            story.append(Paragraph(contact_text, self.styles['contact']))
        
        story.append(Spacer(1, 12))
        return story
    
    def _create_summary_section(self, resume_data, job_analysis):
        """Create professional summary section"""
        story = []
        story.append(Paragraph("PROFESSIONAL SUMMARY", self.styles['section_heading']))
        story.append(Paragraph(resume_data['summary'], self.styles['body_text']))
        story.append(Spacer(1, 8))
        return story
    
    def _create_skills_section(self, resume_data, job_analysis):
        """Create skills section with job-relevant highlighting"""
        story = []
        story.append(Paragraph("CORE COMPETENCIES", self.styles['section_heading']))
        
        skills = resume_data['skills']
        
        # Highlight job-relevant skills if job analysis is available
        if job_analysis:
            relevant_skills = self._highlight_relevant_skills(skills, job_analysis)
            skills_text = " • ".join(relevant_skills)
        else:
            skills_text = " • ".join(skills)
        
        story.append(Paragraph(skills_text, self.styles['skills']))
        story.append(Spacer(1, 8))
        return story
    
    def _highlight_relevant_skills(self, user_skills, job_analysis):
        """Highlight skills that match job requirements"""
        if not job_analysis:
            return user_skills
        
        required_skills_lower = {skill.lower() for skill in getattr(job_analysis, 'required_skills', [])}
        preferred_skills_lower = {skill.lower() for skill in getattr(job_analysis, 'preferred_skills', [])}
        
        highlighted_skills = []
        for skill in user_skills:
            if skill.lower() in required_skills_lower:
                highlighted_skills.append(f"<b>{skill}</b>")  # Bold for required skills
            elif skill.lower() in preferred_skills_lower:
                highlighted_skills.append(f"<i>{skill}</i>")  # Italic for preferred skills
            else:
                highlighted_skills.append(skill)
        
        return highlighted_skills
    
    def _create_experience_section(self, resume_data, job_analysis):
        """Create professional experience section"""
        story = []
        story.append(Paragraph("PROFESSIONAL EXPERIENCE", self.styles['section_heading']))
        
        for i, exp in enumerate(resume_data['experience']):
            if not exp.get('job_title') or not exp.get('company'):
                continue
            
            # Job title and company
            job_header = f"{exp['job_title']} | {exp['company']}"
            if exp.get('location'):
                job_header += f" | {exp['location']}"
            
            story.append(Paragraph(job_header, self.styles['job_title']))
            
            # Date range
            date_range = self._format_date_range(exp)
            if date_range:
                story.append(Paragraph(date_range, self.styles['job_details']))
            
            # Job description
            if exp.get('description'):
                formatted_description = self._format_job_description(exp['description'])
                story.append(Paragraph(formatted_description, self.styles['body_text']))
            
            # Add space between jobs (except for last one)
            if i < len(resume_data['experience']) - 1:
                story.append(Spacer(1, 10))
        
        story.append(Spacer(1, 8))
        return story
    
    def _format_date_range(self, exp):
        """Format date range for experience entries"""
        date_parts = []
        
        if exp.get('start_date'):
            if hasattr(exp['start_date'], 'strftime'):
                date_parts.append(exp['start_date'].strftime('%B %Y'))
            else:
                date_parts.append(str(exp['start_date']))
        
        if exp.get('current'):
            date_parts.append('Present')
        elif exp.get('end_date'):
            if hasattr(exp['end_date'], 'strftime'):
                date_parts.append(exp['end_date'].strftime('%B %Y'))
            else:
                date_parts.append(str(exp['end_date']))
        
        return ' - '.join(date_parts) if date_parts else ''
    
    def _format_job_description(self, description):
        """Format job description with proper bullet points"""
        if not description:
            return ""
        
        lines = description.strip().split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Ensure bullet points
            if not line.startswith(('•', '◦', '-', '*')):
                line = f"• {line}"
            
            formatted_lines.append(line)
        
        return '<br/>'.join(formatted_lines)
    
    def _create_education_section(self, resume_data):
        """Create education section"""
        story = []
        story.append(Paragraph("EDUCATION", self.styles['section_heading']))
        
        for edu in resume_data['education']:
            if not edu.get('degree') or not edu.get('school'):
                continue
            
            # Degree and school
            edu_header = f"{edu['degree']} | {edu['school']}"
            story.append(Paragraph(edu_header, self.styles['education']))
            
            # Additional details
            details = []
            if edu.get('graduation_date'):
                if hasattr(edu['graduation_date'], 'strftime'):
                    details.append(edu['graduation_date'].strftime('%B %Y'))
                else:
                    details.append(str(edu['graduation_date']))
            
            if edu.get('gpa'):
                details.append(f"GPA: {edu['gpa']}")
            
            if details:
                story.append(Paragraph(' | '.join(details), self.styles['job_details']))
            
            # Achievements
            if edu.get('achievements'):
                achievements = self._format_achievements(edu['achievements'])
                story.append(Paragraph(achievements, self.styles['body_text']))
            
            story.append(Spacer(1, 6))
        
        return story
    
    def _format_achievements(self, achievements):
        """Format education achievements"""
        if not achievements:
            return ""
        
        lines = achievements.strip().split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith(('•', '◦', '-', '*')):
                line = f"• {line}"
            if line:
                formatted_lines.append(line)
        
        return '<br/>'.join(formatted_lines)
    
    def _create_additional_sections(self, resume_data):
        """Create additional sections (certifications, projects, etc.)"""
        story = []
        
        # Certifications
        if resume_data.get('certifications'):
            story.append(Paragraph("CERTIFICATIONS", self.styles['section_heading']))
            certs = resume_data['certifications']
            if isinstance(certs, list):
                cert_text = '<br/>'.join([f"• {cert}" for cert in certs if cert.strip()])
            else:
                cert_lines = [f"• {line.strip()}" for line in certs.split('\n') if line.strip()]
                cert_text = '<br/>'.join(cert_lines)
            
            story.append(Paragraph(cert_text, self.styles['body_text']))
            story.append(Spacer(1, 6))
        
        # Projects
        if resume_data.get('projects'):
            story.append(Paragraph("KEY PROJECTS", self.styles['section_heading']))
            projects = resume_data['projects']
            if isinstance(projects, list):
                project_text = '<br/>'.join([f"• {proj}" for proj in projects if proj.strip()])
            else:
                project_lines = [f"• {line.strip()}" for line in projects.split('\n') if line.strip()]
                project_text = '<br/>'.join(project_lines)
            
            story.append(Paragraph(project_text, self.styles['body_text']))
            story.append(Spacer(1, 6))
        
        # Languages
        if resume_data.get('languages'):
            story.append(Paragraph("LANGUAGES", self.styles['section_heading']))
            story.append(Paragraph(resume_data['languages'], self.styles['body_text']))
            story.append(Spacer(1, 6))
        
        return story


def create_jd_targeted_builder(builder):
    """Create the job description targeted builder with fixed step visibility"""
    
    st.markdown("### 📋 Step 1: Job Description Analysis")
    
    # Sample job descriptions - define outside any conditional logic
    sample_jds = {
        "Software Engineer": """Software Engineer - Full Stack Developer

We are seeking a skilled Full Stack Developer to join our innovative tech team.

Requirements:
- Bachelor's degree in Computer Science or related field
- 3+ years experience with Python, JavaScript, React
- Experience with SQL databases and NoSQL
- Knowledge of cloud platforms (AWS, GCP, or Azure)
- Strong problem-solving and communication skills
- Experience with Git, Docker, and CI/CD pipelines

Responsibilities:
- Develop and maintain scalable web applications
- Collaborate with product managers and designers
- Write clean, maintainable, and testable code
- Participate in code reviews and technical discussions
- Optimize application performance and scalability

Preferred:
- Experience with microservices architecture
- Knowledge of DevOps practices
- Open source contributions""",
        
        "Data Scientist": """Data Scientist - Machine Learning Engineer

Join our data science team to build ML models that drive business decisions.

Requirements:
- Master's degree in Data Science, Statistics, or related field
- 4+ years experience with Python, R, SQL
- Strong background in machine learning and statistics
- Experience with TensorFlow, PyTorch, or scikit-learn
- Knowledge of big data technologies (Spark, Hadoop)
- Excellent analytical and problem-solving skills

Responsibilities:
- Design and implement machine learning models
- Analyze large datasets to extract insights
- Collaborate with engineering teams for model deployment
- Present findings to stakeholders
- Stay current with ML research and best practices

Preferred:
- PhD in quantitative field
- Experience with MLOps and model monitoring
- Publications in ML conferences""",

        "Product Manager": """Product Manager - Digital Products

We're looking for an experienced Product Manager to lead our digital product strategy.

Requirements:
- Bachelor's degree in Business, Engineering, or related field
- 5+ years product management experience
- Experience with Agile/Scrum methodologies
- Strong analytical and data-driven decision making
- Excellent communication and leadership skills
- Experience with product analytics tools

Responsibilities:
- Define product roadmap and strategy
- Work with cross-functional teams
- Conduct market research and competitive analysis
- Define and track key product metrics
- Manage product lifecycle from conception to launch

Preferred:
- MBA or advanced degree
- Experience in SaaS or tech industry
- Technical background preferred"""
    }
    
    # Job description input with better UX
    with st.container():
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Use session state to persist the job description
            if 'job_description_text' not in st.session_state:
                st.session_state.job_description_text = ""
            
            job_description = st.text_area(
                "Paste Job Description Here",
                value=st.session_state.job_description_text,
                height=200,
                placeholder="""Example job posting:

Software Engineer - Full Stack Developer

We are seeking a skilled Full Stack Developer to join our team...

Requirements:
- 3+ years experience with Python, JavaScript
- Experience with React, Node.js
- Knowledge of SQL databases
- Bachelor's degree in Computer Science
- Strong problem-solving skills
- Experience with cloud platforms (AWS/GCP)

Responsibilities:
- Develop and maintain web applications
- Collaborate with cross-functional teams
- Write clean, maintainable code
- Participate in code reviews
                """,
                help="Paste the complete job description including requirements, responsibilities, and company info",
                key="job_desc_input"
            )
            
            # Update session state when text changes
            if job_description != st.session_state.job_description_text:
                st.session_state.job_description_text = job_description
        
        with col2:
            st.markdown("#### 💡 Tips")
            st.info("""
            **Better Job Analysis:**
            - Include complete posting
            - Don't edit requirements
            - Include company info
            - Paste responsibilities
            """)
            
            # Fixed sample job descriptions section
            st.markdown("#### 📝 Sample Job Descriptions")
            
            # Initialize selected sample in session state
            if 'selected_sample' not in st.session_state:
                st.session_state.selected_sample = ""
            
            # Use selectbox with automatic loading
            selected_sample = st.selectbox(
                "Choose a sample to load:",
                [""] + list(sample_jds.keys()),  # Empty option first
                key="sample_selector",
                help="Select a sample job description to get started quickly"
            )
            
            # Load sample when selection changes
            if selected_sample and selected_sample != "" and selected_sample != st.session_state.get('last_loaded_sample'):
                st.session_state.job_description_text = sample_jds[selected_sample]
                st.session_state.last_loaded_sample = selected_sample
                st.success(f"✅ Loaded {selected_sample} sample")
                st.rerun()
    
    # Analysis button and results
    if st.session_state.job_description_text.strip():
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            if st.button("🔍 Analyze Job", type="primary", use_container_width=True):
                with st.spinner("🤖 Analyzing job requirements..."):
                    try:
                        job_analysis = builder.llm_assistant.analyze_job_description(st.session_state.job_description_text)
                        st.session_state.job_analysis = job_analysis
                        st.session_state.analyzed_jd = st.session_state.job_description_text
                        st.session_state.analysis_complete = True
                        st.success("✅ Analysis complete!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
        
        with col2:
            # Quick analysis without LLM
            if st.button("⚡ Quick Analysis", use_container_width=True):
                with st.spinner("📊 Performing quick analysis..."):
                    try:
                        job_analysis = builder.llm_assistant._fallback_job_analysis(st.session_state.job_description_text)
                        st.session_state.job_analysis = job_analysis
                        st.session_state.analyzed_jd = st.session_state.job_description_text
                        st.session_state.analysis_complete = True
                        st.success("✅ Quick analysis complete!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Quick analysis failed: {str(e)}")
        
        with col3:
            st.info("**AI Analysis:** Deep analysis with personalized suggestions")
            st.info("**Quick Analysis:** Basic keyword extraction (no API required)")
    
    # Display analysis results and Step 2 ONLY if analysis is complete
    if st.session_state.get('analysis_complete', False) and 'job_analysis' in st.session_state:
        
        # Display Job Analysis Results
        display_job_analysis_results(st.session_state.job_analysis)
        
        # Step 2: Resume Building
        st.markdown("---")
        st.markdown("### 📝 Step 2: Build Your Targeted Resume")
        st.markdown("Now let's create a resume perfectly tailored to this job!")
        
        # Initialize resume data in session state if not exists
        if 'resume_data' not in st.session_state:
            st.session_state.resume_data = {}
        
        # Create the resume form
        resume_data = create_guided_resume_form(builder, st.session_state.job_analysis)
        
        # Update session state with resume data
        st.session_state.resume_data = resume_data
        
        # Final actions - show only if minimum data is provided
        if resume_data and resume_data.get('name') and resume_data.get('summary'):
            st.markdown("---")
            create_resume_actions(resume_data, st.session_state.job_analysis)
    
    # Clear analysis button (for testing/debugging)
    if st.session_state.get('analysis_complete', False):
        st.markdown("---")
        if st.button("🔄 Start Over", help="Clear analysis and start with new job description"):
            # Clear all relevant session state
            keys_to_clear = ['analysis_complete', 'job_analysis', 'analyzed_jd', 'job_description_text', 'resume_data', 'last_loaded_sample', 'selected_sample']
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

def display_job_analysis_results(job_analysis):
    """Display the job analysis results in a nice format"""
    
    st.markdown("#### 📊 Job Analysis Results")
    
    # Detailed breakdown
    with st.expander("🔍 Detailed Analysis", expanded=True):
        tab1, tab2, tab3, tab4 = st.tabs(["Skills", "Responsibilities", "Requirements", "Company"])
        
        with tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**🎯 Required Skills:**")
                if job_analysis.required_skills:
                    for skill in job_analysis.required_skills:
                        st.markdown(f"• {skill}")
                else:
                    st.info("No required skills identified")
            
            with col2:
                st.markdown("**⭐ Preferred Skills:**")
                if job_analysis.preferred_skills:
                    for skill in job_analysis.preferred_skills:
                        st.markdown(f"• {skill}")
                else:
                    st.info("No preferred skills identified")
        
        with tab2:
            st.markdown("**💼 Key Responsibilities:**")
            if job_analysis.key_responsibilities:
                for i, resp in enumerate(job_analysis.key_responsibilities, 1):
                    st.markdown(f"{i}. {resp}")
            else:
                st.info("No specific responsibilities identified")
        
        with tab3:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📚 Education Requirements:**")
                st.info(job_analysis.education_requirements)
            
            with col2:
                st.markdown("**💼 Experience Requirements:**")
                st.info(job_analysis.experience_requirements)
        
        with tab4:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**🏢 Industry:**")
                st.info(job_analysis.industry)
            
            with col2:
                st.markdown("**🎭 Company Culture:**")
                st.info(job_analysis.company_culture)

def create_guided_resume_form(builder, job_analysis):
    """Create the guided resume form with AI assistance"""
    
    resume_data = {}
    
    # Personal Information
    with st.expander("👤 Personal Information", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            resume_data['name'] = st.text_input("Full Name *", placeholder="John Doe", key="name_input")
            resume_data['email'] = st.text_input("Email *", placeholder="john.doe@email.com", key="email_input")
            resume_data['phone'] = st.text_input("Phone", placeholder="+1 (555) 123-4567", key="phone_input")
        
        with col2:
            resume_data['location'] = st.text_input("Location", placeholder="San Francisco, CA", key="location_input")
            resume_data['linkedin'] = st.text_input("LinkedIn", placeholder="linkedin.com/in/johndoe", key="linkedin_input")
            resume_data['website'] = st.text_input("Portfolio/Website", placeholder="johndoe.com", key="website_input")
    
    # Professional Summary with AI
    with st.expander("📋 Professional Summary (AI-Enhanced)", expanded=True):
        
        # AI assistance buttons
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🤖 Generate AI Summary", key="generate_summary_btn"):
                if resume_data.get('name'):
                    with st.spinner("Creating personalized summary..."):
                        try:
                            user_context = {
                                'name': resume_data.get('name', ''),
                                'skills': resume_data.get('skills', []),
                                'experience': resume_data.get('experience', []),
                                'education': resume_data.get('education', [])
                            }
                            guidance = builder.llm_assistant.generate_resume_guidance(job_analysis, user_context)
                            st.session_state.ai_summary = guidance.suggested_summary
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to generate summary: {str(e)}")
                else:
                    st.warning("Please enter your name first")
        
        with col2:
            if st.button("🎯 Show Summary Tips", key="show_tips_btn"):
                st.session_state.show_summary_tips = True
                st.rerun()
        
        # Display AI suggestion
        if st.session_state.get('ai_summary'):
            st.markdown("**🤖 AI-Generated Summary:**")
            st.success(st.session_state.ai_summary)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📋 Use This Summary", key="use_ai_summary_btn"):
                    st.session_state.selected_summary = st.session_state.ai_summary
                    st.rerun()
            with col2:
                if st.button("🔄 Generate Another", key="regenerate_summary_btn"):
                    if 'ai_summary' in st.session_state:
                        del st.session_state.ai_summary
                    st.rerun()
        
        # Show tips if requested
        if st.session_state.get('show_summary_tips'):
            st.markdown("**💡 Summary Tips for This Job:**")
            tips = [
                f"Mention {len(job_analysis.required_skills)} key skills: {', '.join(job_analysis.required_skills[:3])}...",
                f"Highlight experience relevant to: {job_analysis.industry}",
                f"Target {job_analysis.role_level} level positioning",
                "Use 2-3 sentences with quantified achievements",
                "Include keywords from job description naturally"
            ]
            for tip in tips:
                st.markdown(f"• {tip}")
        
        # Summary input
        default_summary = st.session_state.get('selected_summary', '')
        resume_data['summary'] = st.text_area(
            "Professional Summary *",
            value=default_summary,
            height=120,
            placeholder="Write a compelling summary that highlights your most relevant experience and skills for this specific role...",
            help="Your summary should be 2-3 sentences highlighting your most relevant qualifications",
            key="summary_input"
        )
        
        # Real-time optimization
        if resume_data['summary'] and st.button("✨ Optimize for Job", key="optimize_summary_btn"):
            with st.spinner("Optimizing summary..."):
                try:
                    optimized = builder.llm_assistant.optimize_resume_section(
                        "summary", resume_data['summary'], job_analysis
                    )
                    st.session_state.optimized_summary = optimized
                    st.rerun()
                except Exception as e:
                    st.error(f"Optimization failed: {str(e)}")
        
        if st.session_state.get('optimized_summary'):
            st.markdown("**✨ Optimized Version:**")
            st.info(st.session_state.optimized_summary)
            if st.button("Use Optimized Version", key="use_optimized_btn"):
                st.session_state.selected_summary = st.session_state.optimized_summary
                if 'optimized_summary' in st.session_state:
                    del st.session_state.optimized_summary
                st.rerun()
    
    # Skills with alignment tracking
    with st.expander("🔧 Skills (Job-Aligned)", expanded=True):
        
        # Show job requirements
        display_skill_requirements(job_analysis)
        
        # Skills input
        skills_input = st.text_area(
            "Your Skills (comma-separated)",
            placeholder="Python, JavaScript, React, SQL, Project Management, Team Leadership...",
            height=100,
            help="List both technical and soft skills. Focus on those mentioned in the job posting.",
            key="skills_input"
        )
        
        if skills_input:
            user_skills = [skill.strip() for skill in skills_input.split(',') if skill.strip()]
            resume_data['skills'] = user_skills
            
            # Real-time skill analysis
            analyze_skill_alignment(user_skills, job_analysis)
    
    # Experience section with AI help
    with st.expander("💼 Work Experience (AI-Enhanced)", expanded=True):
        num_experiences = st.number_input("Number of work experiences", min_value=1, max_value=10, value=2, key="num_exp")
        resume_data['experience'] = []
        
        for i in range(num_experiences):
            st.markdown(f"#### 💼 Experience {i+1}")
            exp = create_experience_entry(i, builder, job_analysis)
            resume_data['experience'].append(exp)
    
    # Education section
    with st.expander("🎓 Education", expanded=True):
        resume_data['education'] = create_education_section()
    
    # Additional sections
    with st.expander("📚 Additional Sections", expanded=False):
        resume_data.update(create_additional_sections())
    
    # Real-time resume scoring
    if resume_data.get('name') and resume_data.get('summary'):
        display_resume_score(resume_data, job_analysis)
    
    return resume_data

def display_skill_requirements(job_analysis):
    """Display skill requirements from job analysis"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🎯 Required Skills:**")
        if job_analysis.required_skills:
            for skill in job_analysis.required_skills[:10]:
                st.markdown(f"• {skill}")
            if len(job_analysis.required_skills) > 10:
                st.caption(f"... and {len(job_analysis.required_skills) - 10} more")
        else:
            st.info("No specific required skills identified")
    
    with col2:
        st.markdown("**⭐ Preferred Skills:**")
        if job_analysis.preferred_skills:
            for skill in job_analysis.preferred_skills[:10]:
                st.markdown(f"• {skill}")
            if len(job_analysis.preferred_skills) > 10:
                st.caption(f"... and {len(job_analysis.preferred_skills) - 10} more")
        else:
            st.info("No preferred skills specified")

def analyze_skill_alignment(user_skills, job_analysis):
    """Analyze and display skill alignment"""
    
    # required_skills_lower = set(skill.lower() for skill in job_analysis.required_skills)
    # preferred_skills_lower = set(skill.lower() for skill in job_analysis.preferred_skills)
    # user_skills_lower = set(skill.lower() for skill in user_skills)
    
    # # Calculate matches
    # required_matches = required_skills_lower.intersection(user_skills_lower)
    # preferred_matches = preferred_skills_lower.intersection(user_skills_lower)
    # missing_required = required_skills_lower - user_skills_lower
    # missing_preferred = preferred_skills_lower - user_skills_lower
    
    # Display alignment metrics
    # col1, col2, col3, col4 = st.columns(4)
    
    # with col1:
    #     req_percentage = (len(required_matches) / max(len(required_skills_lower), 1)) * 100
    #     st.metric("Required Skills Match", f"{len(required_matches)}/{len(required_skills_lower)}")
    #     st.progress(req_percentage / 100)
    
    # with col2:
    #     pref_percentage = (len(preferred_matches) / max(len(preferred_skills_lower), 1)) * 100
    #     st.metric("Preferred Skills Match", f"{len(preferred_matches)}/{len(preferred_skills_lower)}")
    #     st.progress(pref_percentage / 100)
    
    # with col3:
    #     st.metric("Missing Required", len(missing_required))
    #     if missing_required:
    #         st.error("❌ Skills needed")
    
    # with col4:
    #     st.metric("Missing Preferred", len(missing_preferred))
    #     if missing_preferred:
    #         st.warning("⚠️ Nice to have")
    
    # Detailed breakdown
    # if st.checkbox("Show detailed skill breakdown", key="skill_breakdown_cb"):
    #     col1, col2 = st.columns(2)
        
        # with col1:
        #     st.markdown("**✅ Matched Required:**")
        #     for skill in sorted(required_matches):
        #         st.success(f"• {skill.title()}")
            
        #     st.markdown("**❌ Missing Required:**")
        #     for skill in sorted(missing_required):
        #         st.error(f"• {skill.title()}")
        
        # with col2:
        #     st.markdown("**✅ Matched Preferred:**")
        #     for skill in sorted(preferred_matches):
        #         st.success(f"• {skill.title()}")
            
        #     st.markdown("**⚠️ Missing Preferred:**")
        #     for skill in sorted(missing_preferred):
        #         st.warning(f"• {skill.title()}")

def create_experience_entry(index, builder, job_analysis):
    """Create a single experience entry with AI assistance"""
    
    exp = {}
    
    # Basic info
    col1, col2 = st.columns(2)
    
    with col1:
        exp['job_title'] = st.text_input(f"Job Title *", key=f"title_{index}")
        exp['company'] = st.text_input(f"Company *", key=f"company_{index}")
        exp['location'] = st.text_input(f"Location", key=f"location_{index}")
    
    with col2:
        exp['start_date'] = st.date_input(f"Start Date", key=f"start_{index}")
        exp['end_date'] = st.date_input(f"End Date", key=f"end_{index}")
        exp['current'] = st.checkbox(f"Current Position", key=f"current_{index}")
    
    # Description with AI help
    st.markdown(f"**📝 Job Description for {exp.get('job_title', 'Position')}:**")
    
    # Description input
    exp['description'] = st.text_area(
        f"Description *",
        height=150,
        key=f"desc_input_{index}",
        placeholder="• Developed and maintained web applications using React and Node.js\n• Led a team of 5 developers on multiple projects\n• Improved application performance by 40% through optimization\n• Collaborated with product managers to define requirements",
        help="Use bullet points, start with action verbs, and quantify achievements when possible"
    )
    
    return exp

def create_education_section():
    """Create education section"""
    
    num_education = st.number_input("Number of education entries", min_value=1, max_value=5, value=1, key="num_edu")
    education_data = []
    
    for i in range(num_education):
        st.markdown(f"#### 🎓 Education {i+1}")
        edu = {}
        
        col1, col2 = st.columns(2)
        
        with col1:
            edu['degree'] = st.text_input(f"Degree *", key=f"degree_{i}")
            edu['school'] = st.text_input(f"School/University *", key=f"school_{i}")
        
        with col2:
            edu['graduation_date'] = st.date_input(f"Graduation Date", key=f"grad_{i}")
            edu['gpa'] = st.text_input(f"GPA (optional)", key=f"gpa_{i}")
        
        edu['achievements'] = st.text_area(
            f"Achievements/Activities",
            key=f"achievements_{i}",
            placeholder="• Dean's List\n• Relevant coursework\n• Academic projects",
            height=80
        )
        
        education_data.append(edu)
    
    return education_data

def create_additional_sections():
    """Create additional resume sections"""
    
    additional_data = {}
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🏆 Certifications:**")
        certifications = st.text_area(
            "Certifications",
            placeholder="• AWS Certified Solutions Architect\n• Google Cloud Professional Developer\n• PMP Certification",
            height=100,
            key="certifications"
        )
        additional_data['certifications'] = [cert.strip() for cert in certifications.split('\n') if cert.strip()]
        
        st.markdown("**🌐 Languages:**")
        additional_data['languages'] = st.text_input(
            "Languages",
            placeholder="English (Native), Spanish (Fluent), French (Intermediate)",
            key="languages"
        )
    
    with col2:
        st.markdown("**🚀 Projects:**")
        projects = st.text_area(
            "Projects",
            placeholder="• E-commerce Platform: Full-stack application with React/Node.js\n• ML Recommendation System: Python-based system with 85% accuracy",
            height=100,
            key="projects"
        )
        additional_data['projects'] = [proj.strip() for proj in projects.split('\n') if proj.strip()]
        
        st.markdown("**🎯 Interests:**")
        interests = st.text_area(
            "Interests/Hobbies",
            placeholder="• Open source contributions\n• Technical writing\n• Hiking and photography",
            height=100,
            key="interests"
        )
        additional_data['interests'] = interests
    
    return additional_data

def display_resume_score(resume_data, job_analysis):
    """Display real-time resume optimization score"""
    
    st.markdown("---")
    st.markdown("### 🎯 Resume Optimization Score")
    
    # Calculate score components
    scores = calculate_resume_scores(resume_data, job_analysis)
    
    # Overall score
    overall_score = sum(scores.values()) / len(scores) if scores else 0
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Score gauge
        st.metric("Overall Score", f"{overall_score:.0f}/100")
        
        # Color-coded feedback
        if overall_score >= 85:
            st.success("🎯 Excellent! Resume is well-aligned")
        elif overall_score >= 70:
            st.warning("⚡ Good! Some improvements possible")
        elif overall_score >= 50:
            st.warning("🔧 Needs optimization")
        else:
            st.error("❌ Significant improvements needed")
    
    with col2:
        # Score breakdown
        st.markdown("**Score Breakdown:**")
        
        for component, score in scores.items():
            # Progress bar with color coding
            if score >= 80:
                st.success(f"{component}: {score:.0f}/100")
            elif score >= 60:
                st.warning(f"{component}: {score:.0f}/100")
            else:
                st.error(f"{component}: {score:.0f}/100")
            
            st.progress(score / 100)

def calculate_resume_scores(resume_data, job_analysis):
    """Calculate detailed resume scores"""
    
    scores = {}
    
    # Skills alignment score
    # if resume_data.get('skills') and job_analysis.required_skills:
    #     user_skills = set(skill.lower() for skill in resume_data['skills'])
    #     required_skills = set(skill.lower() for skill in job_analysis.required_skills)
    #     alignment = len(user_skills.intersection(required_skills)) / len(required_skills)
    #     scores['Skills Alignment'] = alignment * 100
    # else:
    #     scores['Skills Alignment'] = 0
    
    # Summary relevance score
    if resume_data.get('summary') and job_analysis.required_skills:
        summary_lower = resume_data['summary'].lower()
        keyword_matches = sum(1 for skill in job_analysis.required_skills 
                            if skill.lower() in summary_lower)
        scores['Summary Relevance'] = min((keyword_matches / len(job_analysis.required_skills)) * 100, 100)
    else:
        scores['Summary Relevance'] = 0
    
    # Experience relevance score
    # if resume_data.get('experience') and job_analysis.key_responsibilities:
    #     exp_text = ' '.join([exp.get('description', '') for exp in resume_data['experience']]).lower()
    #     resp_matches = sum(1 for resp in job_analysis.key_responsibilities 
    #                      if any(word in exp_text for word in resp.lower().split()[:3]))
    #     scores['Experience Relevance'] = min((resp_matches / max(len(job_analysis.key_responsibilities), 1)) * 100, 100)
    # else:
    #     scores['Experience Relevance'] = 0
    
    # Completeness score
    required_fields = ['name', 'email', 'summary', 'skills', 'experience']
    completed_fields = sum(1 for field in required_fields if resume_data.get(field))
    scores['Completeness'] = (completed_fields / len(required_fields)) * 100
    
    return scores

# FIXED PDF Generation - Streamlit integration functions
def create_pdf_generation_ui(resume_data, job_analysis=None):
    """Create PDF generation UI for Streamlit - FIXED VERSION"""
    st.markdown("### 📄 Generate PDF Resume")
    
    if not PDF_AVAILABLE:
        st.error("❌ PDF generation requires reportlab. Install with: `pip install reportlab`")
        return
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        template_style = st.selectbox(
            "Choose Template Style",
            ['professional', 'modern', 'compact'],
            help="Select the PDF template style",
            key="pdf_template_style"
        )
    
    with col2:
        filename = st.text_input(
            "PDF Filename",
            value=f"{resume_data.get('name', 'resume').replace(' ', '_')}_resume.pdf",
            help="Name for the generated PDF file",
            key="pdf_filename"
        )
    
    with col3:
        st.markdown("**Template Preview:**")
        template_descriptions = {
            'professional': "📋 Classic layout, 0.75\" margins",
            'modern': "🎨 Clean design, 0.5\" margins",
            'compact': "📏 Space-efficient, 0.6\" margins"
        }
        st.info(template_descriptions[template_style])
    
    # Generation controls
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("📄 Generate PDF Resume", type="primary", use_container_width=True, key="generate_pdf_btn"):
            generate_and_download_pdf(resume_data, job_analysis, template_style, filename)
    
    with col2:
        if st.button("👁️ Preview PDF Content", use_container_width=True, key="preview_pdf_btn"):
            preview_pdf_content(resume_data, job_analysis)

def generate_and_download_pdf(resume_data, job_analysis, template_style, filename):
    """Generate and provide download for PDF resume - FIXED VERSION"""
    with st.spinner("🔄 Generating PDF resume..."):
        try:
            generator = PDFResumeGenerator()
            pdf_data = generator.generate_pdf_resume(resume_data, job_analysis, template_style)
            
            if pdf_data:
                st.success("✅ PDF generated successfully!")
                
                # Create download button - FIXED
                st.download_button(
                    label="⬇️ Download PDF Resume",
                    data=pdf_data,
                    file_name=filename,
                    mime="application/pdf",
                    use_container_width=True,
                    key="download_pdf_btn"
                )
                
                # Show file info
                st.info(f"📊 PDF Size: {len(pdf_data):,} bytes | Template: {template_style.title()}")
                
                # Success message with instructions
                st.success("🎉 Your resume PDF is ready! Click the download button above to save it.")
            else:
                st.error("❌ Failed to generate PDF")
                
        except Exception as e:
            st.error(f"❌ PDF generation error: {str(e)}")
            # Show debug info
            st.error("Debug info: Check if all required fields are filled and try again.")

def preview_pdf_content(resume_data, job_analysis):
    """Show a preview of what will be included in the PDF"""
    st.markdown("#### 👁️ PDF Content Preview")
    
    # Header section
    with st.expander("📋 Header Section", expanded=True):
        st.markdown(f"**Name:** {resume_data.get('name', 'Not provided')}")
        
        contact_info = []
        for field in ['email', 'phone', 'location', 'linkedin', 'website']:
            if resume_data.get(field):
                contact_info.append(f"{field.title()}: {resume_data[field]}")
        
        if contact_info:
            st.markdown("**Contact:** " + " | ".join(contact_info))
    
    # Content sections
    sections = [
        ("Professional Summary", "summary"),
        ("Skills", "skills"),
        ("Professional Experience", "experience"),
        ("Education", "education"),
        ("Certifications", "certifications"),
        ("Projects", "projects"),
        ("Languages", "languages")
    ]
    
    for section_name, field_name in sections:
        if resume_data.get(field_name):
            with st.expander(f"📝 {section_name}"):
                if field_name == "skills" and isinstance(resume_data[field_name], list):
                    st.markdown(" • ".join(resume_data[field_name]))
                elif field_name == "experience":
                    for i, exp in enumerate(resume_data[field_name], 1):
                        st.markdown(f"**{i}. {exp.get('job_title', 'N/A')} - {exp.get('company', 'N/A')}**")
                        if exp.get('description'):
                            st.markdown(exp['description'][:200] + "..." if len(exp['description']) > 200 else exp['description'])
                elif field_name == "education":
                    for i, edu in enumerate(resume_data[field_name], 1):
                        st.markdown(f"**{i}. {edu.get('degree', 'N/A')} - {edu.get('school', 'N/A')}**")
                else:
                    content = resume_data[field_name]
                    if isinstance(content, list):
                        st.markdown("\n".join([f"• {item}" for item in content]))
                    else:
                        st.markdown(content)
    
    # Job alignment info
    if job_analysis:
        with st.expander("🎯 Job Alignment Information"):
            st.info("Job-relevant skills will be highlighted in the PDF")
            
            required_skills = getattr(job_analysis, 'required_skills', [])
            if required_skills and resume_data.get('skills'):
                user_skills = set(skill.lower() for skill in resume_data['skills'])
                relevant_skills = [skill for skill in required_skills if skill.lower() in user_skills]
                
                if relevant_skills:
                    st.success(f"✅ Matching skills to be highlighted: {', '.join(relevant_skills[:5])}")
                    if len(relevant_skills) > 5:
                        st.caption(f"... and {len(relevant_skills) - 5} more")

# FIXED Resume Actions - Removed detailed analysis
def create_resume_actions(resume_data, job_analysis):
    """Create action buttons for the completed resume - FIXED VERSION"""
    
    st.markdown("### 🎬 Resume Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("👁️ Preview Resume", type="primary", use_container_width=True, key="preview_resume_btn"):
            create_resume_preview(resume_data, job_analysis)
    
    with col2:
        if st.button("💾 Save Resume Data", use_container_width=True, key="save_resume_btn"):
            save_resume_data(resume_data, job_analysis)
    
    # PDF Generation section - always show
    st.markdown("---")
    create_pdf_generation_ui(resume_data, job_analysis)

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
        required_skills_lower = set(skill.lower() for skill in job_analysis.required_skills)
        user_skills = resume_data['skills']
        
        skill_display = []
        for skill in user_skills:
            if skill.lower() in required_skills_lower:
                skill_display.append(f"**{skill}** ⭐")  # Highlight relevant skills
            else:
                skill_display.append(skill)
        
        st.markdown(", ".join(skill_display))
    
    # Experience
    if resume_data.get('experience'):
        st.markdown("#### Professional Experience")
        
        for exp in resume_data['experience']:
            if exp.get('job_title') and exp.get('company'):
                st.markdown(f"**{exp['job_title']}** - {exp['company']}")
                
                date_range = ""
                if exp.get('start_date'):
                    date_range = exp['start_date'].strftime('%B %Y')
                if exp.get('end_date') and not exp.get('current'):
                    date_range += f" - {exp['end_date'].strftime('%B %Y')}"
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
                    st.markdown(f"*{edu['graduation_date'].strftime('%B %Y')}*")
                
                if edu.get('gpa'):
                    st.markdown(f"GPA: {edu['gpa']}")
                
                if edu.get('achievements'):
                    st.markdown(edu['achievements'])
                
                st.markdown("")
    
    # Additional sections
    if resume_data.get('certifications'):
        st.markdown("#### Certifications")
        for cert in resume_data['certifications']:
            st.markdown(f"• {cert}")
    
    if resume_data.get('projects'):
        st.markdown("#### Projects")
        for project in resume_data['projects']:
            st.markdown(f"• {project}")
    
    # Alignment summary
    st.markdown("---")
    st.markdown("#### 🎯 Job Alignment Summary")
    
    scores = calculate_resume_scores(resume_data, job_analysis)
    overall_score = sum(scores.values()) / len(scores) if scores else 0
    
    if overall_score >= 80:
        st.success(f"🎯 Excellent alignment! Overall score: {overall_score:.0f}/100")
    elif overall_score >= 70:
        st.warning(f"⚡ Good alignment with room for improvement. Score: {overall_score:.0f}/100")
    else:
        st.error(f"🔧 Needs optimization. Score: {overall_score:.0f}/100")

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
            },
            'creation_date': datetime.now().isoformat(),
            'optimization_scores': calculate_resume_scores(resume_data, job_analysis)
        }
        
        # Convert dates to strings for JSON serialization
        for exp in save_data['resume_data'].get('experience', []):
            if exp.get('start_date'):
                exp['start_date'] = exp['start_date'].isoformat()
            if exp.get('end_date'):
                exp['end_date'] = exp['end_date'].isoformat()
        
        for edu in save_data['resume_data'].get('education', []):
            if edu.get('graduation_date'):
                edu['graduation_date'] = edu['graduation_date'].isoformat()
        
        # Create download link
        import base64
        json_str = json.dumps(save_data, indent=2)
        b64 = base64.b64encode(json_str.encode()).decode()
        filename = f"{resume_data.get('name', 'resume').replace(' ', '_')}_targeted_resume.json"
        
        href = f'<a href="data:file/json;base64,{b64}" download="{filename}">💾 Download Resume Data</a>'
        st.markdown(href, unsafe_allow_html=True)
        
        st.success("✅ Resume data saved! Click the link above to download.")
        st.info("💡 You can import this file later to continue editing or create variations.")
        
    except Exception as e:
        st.error(f"❌ Error saving resume data: {str(e)}")

def create_import_optimizer(builder):
    """Create import and optimize functionality"""
    
    st.markdown("### 📁 Import & Optimize Existing Resume")
    
    uploaded_file = st.file_uploader(
        "Upload your existing resume (JSON format)",
        type=['json'],
        help="Upload a previously saved resume JSON file"
    )
    
    if uploaded_file:
        try:
            json_content = uploaded_file.read()
            imported_data = json.loads(json_content.decode('utf-8'))
            
            # Extract resume data
            resume_data = imported_data.get('resume_data', {})
            
            st.success("✅ Resume imported successfully!")
            
            # Show current resume info
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📋 Current Resume:**")
                st.write(f"Name: {resume_data.get('name', 'N/A')}")
                st.write(f"Skills: {len(resume_data.get('skills', []))}")
                st.write(f"Experience: {len(resume_data.get('experience', []))}")
            
            with col2:
                st.markdown("**📊 Previous Optimization:**")
                if 'optimization_scores' in imported_data:
                    prev_scores = imported_data['optimization_scores']
                    prev_overall = sum(prev_scores.values()) / len(prev_scores)
                    st.write(f"Previous Score: {prev_overall:.0f}/100")
                
                if 'creation_date' in imported_data:
                    st.write(f"Created: {imported_data['creation_date'][:10]}")
            
            # New job description for optimization
            st.markdown("### 🎯 Optimize for New Job")
            
            new_job_desc = st.text_area(
                "Enter new job description to optimize against:",
                height=150,
                placeholder="Paste the job description you want to optimize this resume for..."
            )
            
            if new_job_desc and st.button("🚀 Optimize for New Job"):
                with st.spinner("Analyzing new job and optimizing resume..."):
                    try:
                        # Analyze new job (using fallback if no LLM)
                        if hasattr(builder, 'llm_assistant'):
                            new_job_analysis = builder.llm_assistant.analyze_job_description(new_job_desc)
                        else:
                            # Create a basic analysis structure for fallback
                            new_job_analysis = type('JobAnalysis', (), {
                                'required_skills': [],
                                'preferred_skills': [],
                                'key_responsibilities': [],
                                'experience_requirements': 'As specified in job posting',
                                'education_requirements': 'As specified in job posting',
                                'company_culture': 'Professional environment',
                                'industry': 'Technology',
                                'role_level': 'Mid-level'
                            })()
                        
                        # Show optimization suggestions
                        st.markdown("#### 🔧 Optimization Suggestions")
                        
                        # Skills gap analysis
                        current_skills = set(skill.lower() for skill in resume_data.get('skills', []))
                        required_skills = set(skill.lower() for skill in new_job_analysis.required_skills)
                        missing_skills = required_skills - current_skills
                        
                        if missing_skills:
                            st.warning("**Skills to Add:**")
                            for skill in sorted(missing_skills):
                                st.write(f"• {skill.title()}")
                        else:
                            st.success("✅ Your skills align well with this job!")
                        
                        # Summary optimization (if available)
                        if resume_data.get('summary') and hasattr(builder, 'llm_assistant'):
                            try:
                                optimized_summary = builder.llm_assistant.optimize_resume_section(
                                    "summary", resume_data['summary'], new_job_analysis
                                )
                                
                                st.markdown("**📝 Optimized Summary:**")
                                st.info(optimized_summary)
                            except:
                                st.info("💡 Consider updating your summary to include keywords from this job posting")
                        
                        # Store optimization results
                        st.session_state['optimized_resume'] = resume_data
                        st.session_state['optimization_suggestions'] = {
                            'missing_skills': list(missing_skills),
                            'job_analysis': new_job_analysis
                        }
                        
                        st.success("✅ Optimization analysis complete!")
                    except Exception as e:
                        st.error(f"Optimization failed: {str(e)}")
            
        except Exception as e:
            st.error(f"❌ Error importing resume: {str(e)}")
    
    else:
        st.info("💡 Upload a previously saved resume JSON file to get started with optimization.")

# Main function to replace the original create_enhanced_tab5()
def create_enhanced_tab5():
    """Enhanced Resume Builder tab with JD integration - FIXED VERSION"""
    
    st.markdown('<h2 class="section-header">AI-Powered Resume Builder</h2>', unsafe_allow_html=True)
    
    # Initialize the enhanced builder
    if 'enhanced_builder' not in st.session_state:
        st.session_state['enhanced_builder'] = EnhancedResumeBuilder()
    
    builder = st.session_state['enhanced_builder']
    
    # Main interface
    st.markdown("""
    <div style="background-color: #474747; padding: 1rem; border-radius: 0.5rem; margin-bottom: 1rem;">
        <h3>🎯 Smart Resume Building</h3>
        <p>Our AI analyzes job descriptions and helps you build perfectly aligned resumes!</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Builder mode selection
    builder_mode = st.selectbox(
        "Choose your resume building approach:",
        [
            "🎯 Job-Targeted Resume (AI-Powered)",
            "📋 Quick Template Builder",
            "📁 Import & Optimize Existing Resume",
            "🔄 Resume-to-Job Matcher"
        ]
    )
    
    if builder_mode == "🎯 Job-Targeted Resume (AI-Powered)":
        if builder:
            create_jd_targeted_builder(builder)
        else:
            st.error("Builder not initialized. Please check your imports.")
    
    elif builder_mode == "📋 Quick Template Builder":
        st.info("📋 Template-based builder - Use existing template functionality")
    
    elif builder_mode == "📁 Import & Optimize Existing Resume":
        if builder:
            create_import_optimizer(builder)
        else:
            st.error("Builder not initialized. Please check your imports.")
    
    else:  # Resume-to-Job Matcher
        st.info("🔄 Resume-to-Job Matcher - Coming soon!")

# Usage instructions for integration
"""
INTEGRATION INSTRUCTIONS:

1. Replace your existing tab5 content with:
   ```python
   with tab5:
       create_enhanced_tab5()
   ```

2. Make sure you have the following imports at the top of your file:
   ```python
   import streamlit as st
   import json
   from datetime import datetime
   ```

3. Initialize your builder class properly in the session state:
   ```python
   if 'enhanced_builder' not in st.session_state:
       st.session_state['enhanced_builder'] = YourEnhancedResumeBuilder()
   ```

4. Key fixes in this version:
   - **FIXED PDF DOWNLOAD**: Added proper unique keys to all PDF-related components
   - **REMOVED DETAILED ANALYSIS**: Completely removed the detailed analysis section and button
   - **STREAMLINED ACTIONS**: Now only shows Preview and Save buttons, plus PDF generation
   - **IMPROVED PDF UI**: Better error handling and user feedback for PDF generation
   - **FIXED SESSION STATE**: Proper management of all session state variables

5. PDF Generation Fixes:
   - Added unique keys to all PDF form elements
   - Improved error handling and user feedback
   - Fixed download button implementation
   - Added success messages and file size info

6. Removed Components:
   - Detailed analysis button and functionality
   - All detailed analysis related functions
   - Keyword density calculations (simplified)
   - Complex improvement suggestions

The main issues were:
1. Missing unique keys in PDF generation components causing Streamlit conflicts
2. Detailed analysis section was cluttering the interface
3. PDF download wasn't working due to session state conflicts

This version provides a clean, working PDF download and simplified user experience.
"""