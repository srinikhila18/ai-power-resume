"""
Resume Builder Utilities
Handles resume form data, content generation, and PDF creation.
"""

import os
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
import io
import base64

class ResumeBuilder:
    """Handles resume building functionality."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for the resume."""
        self.header_style = ParagraphStyle(
            'CustomHeader',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=12,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        self.section_style = ParagraphStyle(
            'CustomSection',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=8,
            spaceBefore=12,
            textColor=colors.darkblue,
            borderWidth=1,
            borderColor=colors.darkblue,
            borderPadding=5
        )
        
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            leading=14
        )
        
        self.job_title_style = ParagraphStyle(
            'CustomJobTitle',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=4,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
    
    def create_resume_form(self) -> Dict[str, Any]:
        """Create a comprehensive resume input form in Streamlit."""
        
        st.subheader("📝 Resume Builder Form")
        
        resume_data = {}
        
        # Personal Details
        st.markdown("### 👤 Personal Details")
        col1, col2 = st.columns(2)
        
        with col1:
            resume_data['name'] = st.text_input("Full Name *", placeholder="John Doe")
            resume_data['email'] = st.text_input("Email *", placeholder="john.doe@email.com")
            resume_data['phone'] = st.text_input("Phone", placeholder="+1 (555) 123-4567")
        
        with col2:
            resume_data['location'] = st.text_input("Location", placeholder="City, State")
            resume_data['linkedin'] = st.text_input("LinkedIn URL", placeholder="linkedin.com/in/johndoe")
            resume_data['website'] = st.text_input("Website/Portfolio", placeholder="johndoe.com")
        
        # Professional Summary
        st.markdown("### 📋 Professional Summary")
        resume_data['summary'] = st.text_area(
            "Professional Summary *",
            placeholder="Experienced software engineer with 5+ years of expertise in...",
            height=100
        )
        
        # Skills
        st.markdown("### 🔧 Skills")
        skills_text = st.text_area(
            "Skills (comma-separated)",
            placeholder="Python, JavaScript, React, SQL, Git, Docker, AWS",
            height=80
        )
        resume_data['skills'] = [skill.strip() for skill in skills_text.split(',') if skill.strip()]
        
        # Work Experience
        st.markdown("### 💼 Work Experience")
        num_experiences = st.number_input("Number of work experiences", min_value=1, max_value=10, value=1)
        resume_data['experience'] = []
        
        for i in range(num_experiences):
            with st.expander(f"Work Experience {i+1}", expanded=(i==0)):
                exp = {}
                
                col1, col2 = st.columns(2)
                with col1:
                    exp['job_title'] = st.text_input(f"Job Title {i+1} *", placeholder="Software Engineer", key=f"title_{i}")
                    exp['company'] = st.text_input(f"Company {i+1} *", placeholder="Tech Corp", key=f"company_{i}")
                
                with col2:
                    exp['start_date'] = st.date_input(f"Start Date {i+1}", key=f"start_{i}")
                    exp['end_date'] = st.date_input(f"End Date {i+1}", key=f"end_{i}")
                    exp['current'] = st.checkbox(f"Current Position {i+1}", key=f"current_{i}")
                
                exp['location'] = st.text_input(f"Location {i+1}", placeholder="San Francisco, CA", key=f"location_{i}")
                exp['description'] = st.text_area(
                    f"Job Description {i+1} *",
                    placeholder="• Developed and maintained web applications using React and Node.js\n• Led a team of 5 developers on multiple projects\n• Improved application performance by 40%",
                    height=120,
                    key=f"desc_{i}"
                )
                
                resume_data['experience'].append(exp)
        
        # Education
        st.markdown("### 🎓 Education")
        num_education = st.number_input("Number of education entries", min_value=1, max_value=5, value=1)
        resume_data['education'] = []
        
        for i in range(num_education):
            with st.expander(f"Education {i+1}", expanded=(i==0)):
                edu = {}
                
                col1, col2 = st.columns(2)
                with col1:
                    edu['degree'] = st.text_input(f"Degree {i+1} *", placeholder="Bachelor of Science in Computer Science", key=f"degree_{i}")
                    edu['school'] = st.text_input(f"School/University {i+1} *", placeholder="University of Technology", key=f"school_{i}")
                
                with col2:
                    edu['graduation_date'] = st.date_input(f"Graduation Date {i+1}", key=f"grad_{i}")
                    edu['gpa'] = st.text_input(f"GPA {i+1}", placeholder="3.8/4.0", key=f"gpa_{i}")
                
                edu['location'] = st.text_input(f"Location {i+1}", placeholder="City, State", key=f"edu_loc_{i}")
                edu['achievements'] = st.text_area(
                    f"Achievements/Activities {i+1}",
                    placeholder="• Dean's List for 3 consecutive years\n• President of Computer Science Club\n• Graduated with honors",
                    height=80,
                    key=f"achievements_{i}"
                )
                
                resume_data['education'].append(edu)
        
        # Certifications & Projects
        st.markdown("### 🏆 Certifications & Projects")
        
        certifications = st.text_area(
            "Certifications",
            placeholder="• AWS Certified Solutions Architect\n• Google Cloud Professional Developer\n• Microsoft Azure Developer Associate",
            height=80
        )
        resume_data['certifications'] = [cert.strip() for cert in certifications.split('\n') if cert.strip()]
        
        projects = st.text_area(
            "Projects",
            placeholder="• E-commerce Platform: Built a full-stack e-commerce application using React and Node.js\n• Machine Learning Model: Developed a recommendation system using Python and scikit-learn",
            height=80
        )
        resume_data['projects'] = [proj.strip() for proj in projects.split('\n') if proj.strip()]
        
        # Additional Information
        st.markdown("### 📄 Additional Information")
        resume_data['languages'] = st.text_input("Languages", placeholder="English (Native), Spanish (Fluent), French (Intermediate)")
        resume_data['interests'] = st.text_area("Interests/Hobbies", placeholder="• Open source contribution\n• Reading technical blogs\n• Hiking and photography", height=100)
        
        return resume_data
    
    def generate_pdf(self, resume_data: Dict[str, Any]) -> bytes:
        """Generate PDF resume from the provided data."""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
        
        story = []
        
        # Header
        story.extend(self._create_header(resume_data))
        
        # Professional Summary
        if resume_data.get('summary'):
            story.extend(self._create_summary_section(resume_data))
        
        # Skills Section
        if resume_data.get('skills'):
            story.extend(self._create_skills_section(resume_data))
        
        # Work Experience
        if resume_data.get('experience'):
            story.extend(self._create_experience_section(resume_data))
        
        # Education
        if resume_data.get('education'):
            story.extend(self._create_education_section(resume_data))
        
        # Certifications
        if resume_data.get('certifications'):
            story.extend(self._create_certifications_section(resume_data))
        
        # Projects
        if resume_data.get('projects'):
            story.extend(self._create_projects_section(resume_data))
        
        # Additional Information
        if resume_data.get('languages') or resume_data.get('interests'):
            story.extend(self._create_additional_section(resume_data))
        
        doc.build(story)
        pdf_content = buffer.getvalue()
        buffer.close()
        
        return pdf_content
    
    def _create_header(self, resume_data: Dict[str, Any]) -> List:
        """Create the header section of the resume."""
        story = []
        
        name = resume_data.get('name', 'Your Name')
        story.append(Paragraph(name, self.header_style))
        story.append(Spacer(1, 12))
        
        contact_info = []
        if resume_data.get('email'):
            contact_info.append(resume_data['email'])
        if resume_data.get('phone'):
            contact_info.append(resume_data['phone'])
        if resume_data.get('location'):
            contact_info.append(resume_data['location'])
        if resume_data.get('linkedin'):
            contact_info.append(resume_data['linkedin'])
        if resume_data.get('website'):
            contact_info.append(resume_data['website'])
        
        if contact_info:
            contact_text = " | ".join(contact_info)
            story.append(Paragraph(contact_text, self.normal_style))
            story.append(Spacer(1, 12))
        
        return story
    
    def _create_summary_section(self, resume_data: Dict[str, Any]) -> List:
        """Create the professional summary section."""
        story = []
        story.append(Paragraph("PROFESSIONAL SUMMARY", self.section_style))
        
        summary = resume_data.get('summary', '')
        if summary:
            story.append(Paragraph(summary, self.normal_style))
            story.append(Spacer(1, 12))
        
        return story
    
    def _create_skills_section(self, resume_data: Dict[str, Any]) -> List:
        """Create the skills section."""
        story = []
        story.append(Paragraph("SKILLS", self.section_style))
        
        skills = resume_data.get('skills', [])
        if skills:
            skills_text = ", ".join(skills)
            story.append(Paragraph(skills_text, self.normal_style))
            story.append(Spacer(1, 12))
        
        return story
    
    def _create_experience_section(self, resume_data: Dict[str, Any]) -> List:
        """Create the work experience section."""
        story = []
        story.append(Paragraph("PROFESSIONAL EXPERIENCE", self.section_style))
        
        for exp in resume_data.get('experience', []):
            job_title = exp.get('job_title', '')
            company = exp.get('company', '')
            if job_title and company:
                title_company = f"{job_title} - {company}"
                story.append(Paragraph(title_company, self.job_title_style))
            
            date_location = []
            if exp.get('start_date'):
                start_date = exp['start_date'].strftime('%B %Y')
                date_location.append(start_date)
            
            if exp.get('end_date') and not exp.get('current'):
                end_date = exp['end_date'].strftime('%B %Y')
                date_location.append(end_date)
            elif exp.get('current'):
                date_location.append('Present')
            
            if exp.get('location'):
                date_location.append(exp['location'])
            
            if date_location:
                date_location_text = " | ".join(date_location)
                story.append(Paragraph(date_location_text, self.normal_style))
            
            description = exp.get('description', '')
            if description:
                story.append(Paragraph(description, self.normal_style))
            
            story.append(Spacer(1, 8))
        
        return story
    
    def _create_education_section(self, resume_data: Dict[str, Any]) -> List:
        """Create the education section."""
        story = []
        story.append(Paragraph("EDUCATION", self.section_style))
        
        for edu in resume_data.get('education', []):
            degree = edu.get('degree', '')
            school = edu.get('school', '')
            if degree and school:
                degree_school = f"{degree} - {school}"
                story.append(Paragraph(degree_school, self.job_title_style))
            
            grad_info = []
            if edu.get('graduation_date'):
                grad_date = edu['graduation_date'].strftime('%B %Y')
                grad_info.append(grad_date)
            
            if edu.get('gpa'):
                grad_info.append(f"GPA: {edu['gpa']}")
            
            if edu.get('location'):
                grad_info.append(edu['location'])
            
            if grad_info:
                grad_info_text = " | ".join(grad_info)
                story.append(Paragraph(grad_info_text, self.normal_style))
            
            if edu.get('achievements'):
                story.append(Paragraph(edu['achievements'], self.normal_style))
            
            story.append(Spacer(1, 8))
        
        return story
    
    def _create_certifications_section(self, resume_data: Dict[str, Any]) -> List:
        """Create the certifications section."""
        story = []
        story.append(Paragraph("CERTIFICATIONS", self.section_style))
        
        for cert in resume_data.get('certifications', []):
            story.append(Paragraph(cert, self.normal_style))
        
        story.append(Spacer(1, 12))
        return story
    
    def _create_projects_section(self, resume_data: Dict[str, Any]) -> List:
        """Create the projects section."""
        story = []
        story.append(Paragraph("PROJECTS", self.section_style))
        
        for project in resume_data.get('projects', []):
            story.append(Paragraph(project, self.normal_style))
        
        story.append(Spacer(1, 12))
        return story
    
    def _create_additional_section(self, resume_data: Dict[str, Any]) -> List:
        """Create the additional information section."""
        story = []
        additional_items = []
        
        if resume_data.get('languages'):
            additional_items.append(f"Languages: {resume_data['languages']}")
        
        if resume_data.get('interests'):
            additional_items.append(f"Interests: {resume_data['interests']}")
        
        if additional_items:
            story.append(Paragraph("ADDITIONAL INFORMATION", self.section_style))
            
            for item in additional_items:
                story.append(Paragraph(item, self.normal_style))
            
            story.append(Spacer(1, 12))
        
        return story
    
    def load_template(self, template_name: str) -> Dict[str, Any]:
        """Load a predefined resume template."""
        
        templates = {
            "Software Engineer": {
                "name": "John Doe",
                "email": "john.doe@email.com",
                "phone": "+1 (555) 123-4567",
                "location": "San Francisco, CA",
                "linkedin": "linkedin.com/in/johndoe",
                "website": "johndoe.com",
                "summary": "Experienced software engineer with 5+ years of expertise in full-stack development, specializing in Python, JavaScript, and cloud technologies. Proven track record of delivering scalable applications and leading development teams.",
                "skills": ["Python", "JavaScript", "React", "Node.js", "SQL", "MongoDB", "AWS", "Docker", "Git", "RESTful APIs", "Microservices", "Agile"],
                "experience": [
                    {
                        "job_title": "Senior Software Engineer",
                        "company": "Tech Corp",
                        "start_date": datetime(2022, 1, 1).date(),
                        "end_date": datetime(2024, 1, 1).date(),
                        "current": True,
                        "location": "San Francisco, CA",
                        "description": "• Led development of microservices architecture serving 1M+ users\n• Mentored 3 junior developers and conducted code reviews\n• Improved application performance by 40% through optimization"
                    }
                ],
                "education": [
                    {
                        "degree": "Bachelor of Science in Computer Science",
                        "school": "University of Technology",
                        "graduation_date": datetime(2020, 5, 15).date(),
                        "gpa": "3.8/4.0",
                        "location": "San Francisco, CA",
                        "achievements": "• Dean's List for 3 consecutive years\n• President of Computer Science Club\n• Graduated with honors"
                    }
                ],
                "certifications": [
                    "AWS Certified Solutions Architect",
                    "Google Cloud Professional Developer"
                ],
                "projects": [
                    "E-commerce Platform: Built a full-stack e-commerce application using React and Node.js",
                    "Machine Learning Model: Developed a recommendation system using Python and scikit-learn"
                ],
                "languages": "English (Native), Spanish (Fluent)",
                "interests": "• Open source contribution\n• Reading technical blogs\n• Hiking and photography"
            },
            "Data Scientist": {
                "name": "Jane Smith",
                "email": "jane.smith@email.com",
                "phone": "+1 (555) 987-6543",
                "location": "New York, NY",
                "linkedin": "linkedin.com/in/janesmith",
                "website": "janesmith.com",
                "summary": "Data scientist with 4+ years of experience in machine learning, statistical analysis, and data visualization. Expertise in Python, R, and big data technologies.",
                "skills": ["Python", "R", "SQL", "TensorFlow", "PyTorch", "scikit-learn", "Pandas", "NumPy", "Matplotlib", "Tableau", "AWS", "Spark"],
                "experience": [
                    {
                        "job_title": "Senior Data Scientist",
                        "company": "Data Corp",
                        "start_date": datetime(2021, 3, 1).date(),
                        "end_date": datetime(2024, 1, 1).date(),
                        "current": True,
                        "location": "New York, NY",
                        "description": "• Developed ML models improving business metrics by 25%\n• Led data science team of 5 analysts\n• Created automated reporting dashboards"
                    }
                ],
                "education": [
                    {
                        "degree": "Master of Science in Data Science",
                        "school": "Data University",
                        "graduation_date": datetime(2021, 5, 15).date(),
                        "gpa": "3.9/4.0",
                        "location": "New York, NY",
                        "achievements": "• Thesis: 'Advanced Machine Learning for Predictive Analytics'\n• Teaching Assistant for Statistics 101"
                    }
                ],
                "certifications": [
                    "Google Cloud Professional Data Engineer",
                    "AWS Certified Machine Learning Specialist"
                ],
                "projects": [
                    "Customer Churn Prediction: Built ML model with 85% accuracy",
                    "Sales Forecasting: Time series analysis using ARIMA models"
                ],
                "languages": "English (Native), French (Intermediate)",
                "interests": "• Kaggle competitions\n• Data visualization art\n• Running and yoga"
            }
        }
        
        return templates.get(template_name, {})
    
    def get_pdf_download_link(self, pdf_content: bytes, filename: str = "resume.pdf") -> str:
        """Generate a download link for the PDF."""
        b64 = base64.b64encode(pdf_content).decode()
        href = f'<a href="data:application/pdf;base64,{b64}" download="{filename}" target="_blank">Download PDF</a>'
        return href
    
    def preview_resume(self, resume_data: Dict[str, Any]) -> None:
        """Display a preview of the resume data in Streamlit."""
        
        st.subheader("📄 Resume Preview")
        
        # Personal Details
        with st.expander("Personal Details", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Name:** {resume_data.get('name', 'N/A')}")
                st.write(f"**Email:** {resume_data.get('email', 'N/A')}")
                st.write(f"**Phone:** {resume_data.get('phone', 'N/A')}")
            with col2:
                st.write(f"**Location:** {resume_data.get('location', 'N/A')}")
                st.write(f"**LinkedIn:** {resume_data.get('linkedin', 'N/A')}")
                st.write(f"**Website:** {resume_data.get('website', 'N/A')}")
        
        # Professional Summary
        if resume_data.get('summary'):
            with st.expander("Professional Summary", expanded=True):
                st.write(resume_data['summary'])
        
        # Skills
        if resume_data.get('skills'):
            with st.expander("Skills", expanded=True):
                skills_text = ", ".join(resume_data['skills'])
                st.write(skills_text)
        
        # Work Experience
        if resume_data.get('experience'):
            with st.expander("Work Experience", expanded=True):
                for i, exp in enumerate(resume_data['experience']):
                    st.write(f"**{exp.get('job_title', 'N/A')}** at {exp.get('company', 'N/A')}")
                    st.write(f"*{exp.get('start_date', 'N/A')} - {exp.get('end_date', 'N/A')}*")
                    st.write(exp.get('description', 'N/A'))
                    if i < len(resume_data['experience']) - 1:
                        st.divider()
        
        # Education
        if resume_data.get('education'):
            with st.expander("Education", expanded=True):
                for edu in resume_data['education']:
                    st.write(f"**{edu.get('degree', 'N/A')}** from {edu.get('school', 'N/A')}")
                    st.write(f"*{edu.get('graduation_date', 'N/A')}*")
                    if edu.get('achievements'):
                        st.write(edu['achievements'])
                    st.divider()
        
        # Certifications and Projects
        if resume_data.get('certifications') or resume_data.get('projects'):
            with st.expander("Certifications & Projects", expanded=True):
                if resume_data.get('certifications'):
                    st.write("**Certifications:**")
                    for cert in resume_data['certifications']:
                        st.write(f"• {cert}")
                
                if resume_data.get('projects'):
                    st.write("**Projects:**")
                    for project in resume_data['projects']:
                        st.write(f"• {project}")
