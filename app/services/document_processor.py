"""
Document Processing Service
Handles PDF/DOCX parsing and text extraction for RFP and vendor bid documents.
"""

import os
from typing import Optional
from pathlib import Path
try:
    from pypdf import PdfReader  # Prefer pypdf (newer, better maintained)
except ImportError:
    try:
        import PyPDF2
        PdfReader = PyPDF2.PdfReader  # Fallback to PyPDF2
    except ImportError:
        PdfReader = None
from docx import Document


class DocumentProcessor:
    """Processes and extracts text from various document formats."""
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        if PdfReader is None:
            raise ImportError("Neither pypdf nor PyPDF2 is installed. Please install one: pip install pypdf")
        
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            print(f"Error reading DOCX: {e}")
            return ""
    
    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error reading TXT: {e}")
            return ""
    
    @classmethod
    def process_document(cls, file_path: str) -> Optional[str]:
        """
        Process document based on file extension.
        Returns extracted text or None if unsupported format.
        """
        if not os.path.exists(file_path):
            return None
        
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return cls.extract_text_from_pdf(file_path)
        elif file_ext == '.docx':
            return cls.extract_text_from_docx(file_path)
        elif file_ext == '.txt':
            return cls.extract_text_from_txt(file_path)
        else:
            print(f"Unsupported file format: {file_ext}")
            return None
    
    @classmethod
    def process_uploaded_file(cls, uploaded_file) -> Optional[str]:
        """
        Process uploaded file from Streamlit.
        Saves temporarily and extracts text.
        """
        import tempfile
        
        # Determine file extension
        file_ext = Path(uploaded_file.name).suffix.lower()
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name
        
        try:
            text = cls.process_document(tmp_path)
            return text
        finally:
            # Clean up temp file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

