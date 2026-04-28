"""
PDF processing utilities for resume text extraction
"""
# import PyPDF2
from pypdf import PdfReader
import pdfplumber
import io
import logging
from typing import List, Dict, Optional, Tuple
from config.settings import MAX_FILE_SIZE, SUPPORTED_FORMATS

logger = logging.getLogger(__name__)

class PDFProcessor:
    """Handles PDF processing and text extraction"""
    
    def __init__(self):
        self.supported_formats = SUPPORTED_FORMATS
        self.max_file_size = MAX_FILE_SIZE
    
    def validate_pdf(self, file_content: bytes, filename: str) -> Tuple[bool, str]:
        """
        Validate PDF file before processing
        
        Args:
            file_content: PDF file content as bytes
            filename: Name of the uploaded file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file size
        if len(file_content) > self.max_file_size:
            return False, f"File {filename} is too large. Maximum size is {self.max_file_size / (1024*1024)}MB"
        
        # Check file extension
        if not any(filename.lower().endswith(ext) for ext in self.supported_formats):
            return False, f"File {filename} is not a supported format. Supported formats: {', '.join(self.supported_formats)}"
        
        # Check if it's a valid PDF
        try:
            pdf_file = io.BytesIO(file_content)
            PdfReader(pdf_file)
            return True, ""
        except Exception as e:
            return False, f"File {filename} is not a valid PDF: {str(e)}"
    
    def extract_text_pypdf2(self, file_content: bytes) -> str:
        """
        Extract text from PDF using PyPDF2
        
        Args:
            file_content: PDF file content as bytes
            
        Returns:
            Extracted text as string
        """
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PdfReader(pdf_file)
            text = ""
            
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text with PyPDF2: {str(e)}")
            raise
    
    def extract_text_pdfplumber(self, file_content: bytes) -> str:
        """
        Extract text from PDF using pdfplumber (more accurate for complex layouts)
        
        Args:
            file_content: PDF file content as bytes
            
        Returns:
            Extracted text as string
        """
        try:
            pdf_file = io.BytesIO(file_content)
            text = ""
            
            with pdfplumber.open(pdf_file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {str(e)}")
            raise
    
    def extract_text(self, file_content: bytes, use_pdfplumber: bool = True) -> str:
        """
        Extract text from PDF with fallback method
        
        Args:
            file_content: PDF file content as bytes
            use_pdfplumber: Whether to use pdfplumber first (more accurate)
            
        Returns:
            Extracted text as string
        """
        try:
            if use_pdfplumber:
                return self.extract_text_pdfplumber(file_content)
            else:
                return self.extract_text_pypdf2(file_content)
        except Exception as e:
            logger.warning(f"Primary extraction method failed: {str(e)}")
            # Fallback to alternative method
            try:
                if use_pdfplumber:
                    return self.extract_text_pypdf2(file_content)
                else:
                    return self.extract_text_pdfplumber(file_content)
            except Exception as e2:
                logger.error(f"Both extraction methods failed: {str(e2)}")
                raise
    
    def extract_resume_sections(self, text: str) -> Dict[str, str]:
        """
        Extract different sections from resume text
        
        Args:
            text: Raw resume text
            
        Returns:
            Dictionary with section names as keys and content as values
        """
        sections = {
            "contact": "",
            "summary": "",
            "experience": "",
            "education": "",
            "skills": "",
            "projects": "",
            "certifications": "",
            "languages": ""
        }
        
        lines = text.split('\n')
        current_section = "general"
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect section headers
            lower_line = line.lower()
            
            if any(keyword in lower_line for keyword in ["experience", "work history", "employment"]):
                current_section = "experience"
            elif any(keyword in lower_line for keyword in ["education", "academic", "degree"]):
                current_section = "education"
            elif any(keyword in lower_line for keyword in ["skills", "technical skills", "competencies"]):
                current_section = "skills"
            elif any(keyword in lower_line for keyword in ["projects", "portfolio"]):
                current_section = "projects"
            elif any(keyword in lower_line for keyword in ["certifications", "certificates"]):
                current_section = "certifications"
            elif any(keyword in lower_line for keyword in ["languages", "language"]):
                current_section = "languages"
            elif any(keyword in lower_line for keyword in ["summary", "objective", "profile"]):
                current_section = "summary"
            elif any(keyword in lower_line for keyword in ["email", "phone", "linkedin", "@"]):
                current_section = "contact"
            else:
                # Add content to current section
                if current_section in sections:
                    sections[current_section] += line + "\n"
        
        # Clean up sections
        for key in sections:
            sections[key] = sections[key].strip()
        
        return sections
    
    def process_batch_pdfs(self, files: List[Tuple[str, bytes]]) -> List[Dict[str, any]]:
        """
        Process multiple PDF files in batch
        
        Args:
            files: List of tuples containing (filename, file_content)
            
        Returns:
            List of dictionaries with processing results
        """
        results = []
        
        for filename, file_content in files:
            try:
                # Validate file
                is_valid, error_msg = self.validate_pdf(file_content, filename)
                if not is_valid:
                    results.append({
                        "filename": filename,
                        "success": False,
                        "error": error_msg,
                        "text": "",
                        "sections": {}
                    })
                    continue
                
                # Extract text
                text = self.extract_text(file_content)
                
                # Extract sections
                sections = self.extract_resume_sections(text)
                
                results.append({
                    "filename": filename,
                    "success": True,
                    "error": "",
                    "text": text,
                    "sections": sections
                })
                
            except Exception as e:
                logger.error(f"Error processing {filename}: {str(e)}")
                results.append({
                    "filename": filename,
                    "success": False,
                    "error": str(e),
                    "text": "",
                    "sections": {}
                })
        
        return results
