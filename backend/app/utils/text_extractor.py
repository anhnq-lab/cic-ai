from typing import List, Dict, Any
import io
from uuid import UUID
from PyPDF2 import PdfReader
from docx import Document as DocxDocument

class TextExtractor:
    """Extract text from various document formats"""

    @staticmethod
    def extract_from_pdf(file_bytes: bytes) -> Dict[str, Any]:
        """Extract text from PDF file"""
        pdf_file = io.BytesIO(file_bytes)
        reader = PdfReader(pdf_file)
        
        text_parts = []
        metadata = {
            "num_pages": len(reader.pages),
            "pages": []
        }
        
        for page_num, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text()
            text_parts.append(page_text)
            metadata["pages"].append({
                "page_number": page_num,
                "char_count": len(page_text)
            })
        
        return {
            "text": "\n\n".join(text_parts),
            "metadata": metadata
        }

    @staticmethod
    def extract_from_docx(file_bytes: bytes) -> Dict[str, Any]:
        """Extract text from DOCX file"""
        docx_file = io.BytesIO(file_bytes)
        doc = DocxDocument(docx_file)
        
        text_parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        metadata = {
            "num_paragraphs": len([p for p in doc.paragraphs if p.text.strip()]),
        }
        
        return {
            "text": "\n\n".join(text_parts),
            "metadata": metadata
        }

    @staticmethod
    def extract_from_txt(file_bytes: bytes) -> Dict[str, Any]:
        """Extract text from TXT file"""
        try:
            text = file_bytes.decode('utf-8')
        except UnicodeDecodeError:
            text = file_bytes.decode('latin-1')
        
        metadata = {
            "char_count": len(text),
            "line_count": len(text.split('\n'))
        }
        
        return {
            "text": text,
            "metadata": metadata
        }

    @classmethod
    def extract_text(cls, file_bytes: bytes, file_type: str) -> Dict[str, Any]:
        """Extract text based on file type"""
        extractors = {
            'pdf': cls.extract_from_pdf,
            'docx': cls.extract_from_docx,
            'doc': cls.extract_from_docx,
            'txt': cls.extract_from_txt,
        }
        
        extractor = extractors.get(file_type.lower())
        if not extractor:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        return extractor(file_bytes)
