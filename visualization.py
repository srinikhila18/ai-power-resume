"""
Visualization utilities for displaying results and workflow monitoring
"""
import plotly.graph_objects as go
import plotly.express as px
import plotly.subplots as sp
import pandas as pd
import networkx as nx
import streamlit as st
from typing import List, Dict, Any, Optional
import numpy as np

class ResumeVisualizer:
    """Handles visualization of resume matching results and analysis"""
    
    def __init__(self):
        self.colors = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e',
            'success': '#2ca02c',
            'warning': '#d62728',
            'info': '#9467bd'
        }
    
    def plot_matching_scores(self, results: List[Dict[str, Any]], top_k: int = 10):
        """
        Create a bar chart of matching scores
        
        Args:
            results: List of matching results with similarity scores
            top_k: Number of top results to display
            
        Returns:
            Plotly figure object
        """
        if not results:
            # Return empty figure if no results
            fig = go.Figure()
            fig.add_annotation(
                text="No matching results to display",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )
            return fig
        
        # Prepare data
        top_results = results[:top_k]
        names = [result.get('filename', f'Resume {i+1}') for i, result in enumerate(top_results)]
        scores = [result.get('similarity_score', 0) for result in top_results]
        
        # Create DataFrame
        df = pd.DataFrame({
            'Resume': names,
            'Match Score': scores
        })
        
        # Create bar chart
        fig = px.bar(
            df, 
            x='Resume', 
            y='Match Score',
            title='Resume Matching Scores',
            color='Match Score',
            color_continuous_scale='viridis',
            text='Match Score'
        )
        
        fig.update_traces(
            texttemplate='%{text:.3f}',
            textposition='outside'
        )
        
        fig.update_layout(
            xaxis_title="Resume",
            yaxis_title="Similarity Score",
            yaxis_range=[0, 1],
            height=500,
            showlegend=False
        )
        
        return fig
    
    def plot_skill_analysis(self, job_skills: List[str], resume_skills: List[str], 
                           candidate_name: str = "Candidate"):
        """
        Create a skill comparison chart
        
        Args:
            job_skills: Skills required by the job
            resume_skills: Skills found in the resume
            candidate_name: Name of the candidate
        """
        # Create skill sets
        job_skill_set = set(skill.lower() for skill in job_skills)
        resume_skill_set = set(skill.lower() for skill in resume_skills)
        
        # Calculate overlaps
        matched_skills = job_skill_set.intersection(resume_skill_set)
        missing_skills = job_skill_set - resume_skill_set
        extra_skills = resume_skill_set - job_skill_set
        
        # Prepare data for visualization
        categories = ['Matched Skills', 'Missing Skills', 'Extra Skills']
        counts = [len(matched_skills), len(missing_skills), len(extra_skills)]
        colors = [self.colors['success'], self.colors['warning'], self.colors['info']]
        
        # Create pie chart
        fig = go.Figure(data=[go.Pie(
            labels=categories,
            values=counts,
            hole=0.3,
            marker_colors=colors
        )])
        
        fig.update_layout(
            title=f'Skill Analysis for {candidate_name}',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Display skill details
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("✅ Matched Skills")
            for skill in sorted(matched_skills):
                st.write(f"• {skill.title()}")
        
        with col2:
            st.subheader("❌ Missing Skills")
            for skill in sorted(missing_skills):
                st.write(f"• {skill.title()}")
        
        with col3:
            st.subheader("➕ Extra Skills")
            for skill in sorted(extra_skills):
                st.write(f"• {skill.title()}")
    
    def plot_skill_categories(self, categorized_skills: Dict[str, List[str]]):
        """
        Create a chart showing skills by category
        
        Args:
            categorized_skills: Dictionary with skill categories and skills
        """
        # Prepare data
        categories = []
        counts = []
        
        for category, skills in categorized_skills.items():
            if skills:  # Only include categories with skills
                categories.append(category.replace('_', ' ').title())
                counts.append(len(skills))
        
        if not categories:
            st.info("No skills found to categorize")
            return
        
        # Create bar chart
        fig = px.bar(
            x=categories,
            y=counts,
            title='Skills by Category',
            color=counts,
            color_continuous_scale='plasma'
        )
        
        fig.update_layout(
            xaxis_title="Skill Category",
            yaxis_title="Number of Skills",
            height=400,
            showlegend=False
        )
        
        fig.update_traces(
            text=counts,
            textposition='outside'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def plot_experience_analysis(self, experience_years: List[str]):
        """
        Create a chart showing experience requirements
        
        Args:
            experience_years: List of experience requirements
        """
        if not experience_years:
            st.info("No experience requirements found")
            return
        
        # Extract years from experience strings
        years = []
        for exp in experience_years:
            # Extract numbers from strings like "5+ years of experience"
            import re
            numbers = re.findall(r'\d+', exp)
            if numbers:
                years.extend([int(num) for num in numbers])
        
        if not years:
            st.info("Could not extract years from experience requirements")
            return
        
        # Create histogram
        fig = px.histogram(
            x=years,
            title='Experience Requirements Distribution',
            nbins=10
        )
        
        fig.update_layout(
            xaxis_title="Years of Experience",
            yaxis_title="Frequency",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def plot_workflow_graph(self, G: nx.DiGraph):
        """
        Plot workflow graph using Plotly
        
        Args:
            G: NetworkX directed graph object
        """
        if not G.nodes():
            st.info("No workflow nodes to display")
            return
        
        # Create network layout
        pos = nx.spring_layout(G)
        
        # Create network visualization
        edge_trace = go.Scatter(
            x=[],
            y=[],
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines')

        node_trace = go.Scatter(
            x=[],
            y=[],
            text=[],
            mode='markers+text',
            hoverinfo='text',
            marker=dict(
                showscale=True,
                colorscale='YlGnBu',
                size=20,
                colorbar=dict(
                    thickness=15,
                    title='Node Connections',
                    xanchor='left'
                )
            ))

        # Add edges to trace
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_trace['x'] += tuple([x0, x1, None])
            edge_trace['y'] += tuple([y0, y1, None])

        # Add nodes to trace
        for node in G.nodes():
            x, y = pos[node]
            node_trace['x'] += tuple([x])
            node_trace['y'] += tuple([y])
            # Get node label, defaulting to node name if no label attribute
            node_label = G.nodes[node].get('label', str(node))
            node_trace['text'] += tuple([node_label])

        # Color nodes by number of connections
        node_adjacencies = []
        for node in G.nodes():
            node_adjacencies.append(len(list(G.neighbors(node))))

        node_trace.marker.color = node_adjacencies

        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title='AI Workflow Graph',
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=20,l=5,r=5,t=40),
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                       )

        return fig
    
    def display_resume_summary(self, resume_data: Dict[str, any]):
        """
        Display a summary of resume data
        
        Args:
            resume_data: Dictionary containing resume information
        """
        st.subheader("📄 Resume Summary")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Filename", resume_data.get('filename', 'Unknown'))
            st.metric("Text Length", f"{len(resume_data.get('text', ''))} characters")
            
            # Count sections
            sections = resume_data.get('sections', {})
            non_empty_sections = sum(1 for section in sections.values() if section.strip())
            st.metric("Sections Found", non_empty_sections)
        
        with col2:
            # Display section lengths
            section_lengths = {}
            for section_name, section_text in sections.items():
                if section_text.strip():
                    section_lengths[section_name] = len(section_text)
            
            if section_lengths:
                st.write("**Section Lengths:**")
                for section, length in sorted(section_lengths.items(), key=lambda x: x[1], reverse=True):
                    st.write(f"• {section.title()}: {length} chars")
    
    def display_job_analysis(self, job_requirements: Dict[str, any]):
        """
        Display job requirements analysis
        
        Args:
            job_requirements: Dictionary containing job requirements
        """
        st.subheader("💼 Job Requirements Analysis")
        
        # Skills
        skills = job_requirements.get('skills', [])
        if skills:
            st.write(f"**Required Skills ({len(skills)}):**")
            skill_text = ", ".join(skills[:10])  # Show first 10
            if len(skills) > 10:
                skill_text += f" ... and {len(skills) - 10} more"
            st.write(skill_text)
        
        # Experience
        experience = job_requirements.get('experience_years', [])
        if experience:
            st.write(f"**Experience Requirements:**")
            for exp in experience:
                st.write(f"• {exp}")
        
        # Education
        education = job_requirements.get('education_level', [])
        if education:
            st.write(f"**Education Requirements:**")
            for edu in education:
                st.write(f"• {edu}")
        
        # Certifications
        certifications = job_requirements.get('certifications', [])
        if certifications:
            st.write(f"**Certifications:**")
            for cert in certifications:
                st.write(f"• {cert}")
    
    def display_matching_analysis(self, match_result: Dict[str, any]):
        """
        Display detailed matching analysis for a single resume
        
        Args:
            match_result: Dictionary containing matching analysis
        """
        st.subheader("🎯 Matching Analysis")
        
        # Overall score
        score = match_result.get('similarity_score', 0)
        st.metric("Overall Match Score", f"{score:.3f}")
        
        # Score breakdown
        if 'score_breakdown' in match_result:
            breakdown = match_result['score_breakdown']
            st.write("**Score Breakdown:**")
            
            for component, component_score in breakdown.items():
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.write(f"{component.replace('_', ' ').title()}:")
                with col2:
                    st.progress(component_score)
                    st.write(f"{component_score:.3f}")
        
        # Skill gaps
        if 'skill_gaps' in match_result:
            gaps = match_result['skill_gaps']
            if gaps['missing']:
                st.write("**Missing Skills:**")
                for skill in gaps['missing']:
                    st.write(f"❌ {skill}")
            
            if gaps['matched']:
                st.write("**Matched Skills:**")
                for skill in gaps['matched']:
                    st.write(f"✅ {skill}")
    
    def create_dashboard(self, results: List[Dict[str, any]], 
                        job_requirements: Dict[str, any] = None):
        """
        Create a comprehensive dashboard with all visualizations
        
        Args:
            results: List of matching results
            job_requirements: Job requirements dictionary
        """
        st.title("📊 Resume Matching Dashboard")
        
        # Top-level metrics
        if results:
            top_score = max(result.get('similarity_score', 0) for result in results)
            avg_score = np.mean([result.get('similarity_score', 0) for result in results])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Resumes", len(results))
            with col2:
                st.metric("Best Match Score", f"{top_score:.3f}")
            with col3:
                st.metric("Average Score", f"{avg_score:.3f}")
        
        # Main visualizations
        if results:
            self.plot_matching_scores(results)
        
        if job_requirements:
            self.plot_skill_categories(job_requirements.get('categorized_skills', {}))
            self.plot_experience_analysis(job_requirements.get('experience_years', []))
        
        # Detailed results table
        if results:
            st.subheader("📋 Detailed Results")
            
            # Prepare data for table
            table_data = []
            for i, result in enumerate(results):
                table_data.append({
                    'Rank': i + 1,
                    'Resume': result.get('filename', f'Resume {i+1}'),
                    'Score': f"{result.get('similarity_score', 0):.3f}",
                    'Status': '✅' if result.get('similarity_score', 0) > 0.7 else '⚠️' if result.get('similarity_score', 0) > 0.5 else '❌'
                })
            
            df = pd.DataFrame(table_data)
            st.dataframe(df, use_container_width=True)
