"""
Document processing for legal documents and safety standards
"""

import os
import hashlib
import time
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import PyPDF2
from docx import Document as DocxDocument
from bs4 import BeautifulSoup
import requests
from .models import Document, LegalDocument, DocumentChunk, ProcessingResult, DocumentType, DocumentSource


class DocumentProcessor:
    """Process various document types for the RAG system"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
    def process_document(self, file_path: str, document_type: DocumentType, 
                        source: DocumentSource, metadata: Dict[str, Any] = None) -> ProcessingResult:
        """
        Process a document and create chunks
        
        Args:
            file_path: Path to the document file
            document_type: Type of document
            source: Source of the document
            metadata: Additional metadata
            
        Returns:
            ProcessingResult with processing information
        """
        start_time = time.time()
        errors = []
        warnings = []
        
        try:
            # Read document content
            content = self._read_document(file_path)
            if not content:
                errors.append(f"Could not read content from {file_path}")
                return ProcessingResult(
                    document_id="",
                    chunks_created=0,
                    processing_time=time.time() - start_time,
                    errors=errors
                )
            
            # Create document object
            document_id = self._generate_document_id(file_path, content)
            document = self._create_document(
                document_id, file_path, content, document_type, source, metadata or {}
            )
            
            # Create chunks
            chunks = self._create_chunks(document)
            
            # Extract metadata for legal documents
            extracted_metadata = {}
            if isinstance(document, LegalDocument):
                extracted_metadata = self._extract_legal_metadata(content)
                document.metadata.update(extracted_metadata)
            
            processing_time = time.time() - start_time
            
            return ProcessingResult(
                document_id=document_id,
                chunks_created=len(chunks),
                processing_time=processing_time,
                errors=errors,
                warnings=warnings,
                metadata_extracted=extracted_metadata
            )
            
        except Exception as e:
            errors.append(f"Error processing document: {str(e)}")
            return ProcessingResult(
                document_id="",
                chunks_created=0,
                processing_time=time.time() - start_time,
                errors=errors
            )
    
    def _read_document(self, file_path: str) -> Optional[str]:
        """Read document content based on file type"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return None
            
        try:
            if file_path.suffix.lower() == '.pdf':
                return self._read_pdf(file_path)
            elif file_path.suffix.lower() in ['.docx', '.doc']:
                return self._read_docx(file_path)
            elif file_path.suffix.lower() in ['.txt', '.md']:
                return self._read_text(file_path)
            elif file_path.suffix.lower() in ['.html', '.htm']:
                return self._read_html(file_path)
            else:
                return self._read_text(file_path)  # Fallback
                
        except Exception as e:
            print(f"Error reading document {file_path}: {e}")
            return None
    
    def _read_pdf(self, file_path: Path) -> str:
        """Read PDF document"""
        content = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    content += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
        return content
    
    def _read_docx(self, file_path: Path) -> str:
        """Read DOCX document"""
        try:
            doc = DocxDocument(file_path)
            content = ""
            for paragraph in doc.paragraphs:
                content += paragraph.text + "\n"
            return content
        except Exception as e:
            print(f"Error reading DOCX {file_path}: {e}")
            return ""
    
    def _read_text(self, file_path: Path) -> str:
        """Read text document"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error reading text file {file_path}: {e}")
            return ""
    
    def _read_html(self, file_path: Path) -> str:
        """Read HTML document"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                soup = BeautifulSoup(file.read(), 'html.parser')
                return soup.get_text()
        except Exception as e:
            print(f"Error reading HTML {file_path}: {e}")
            return ""
    
    def _generate_document_id(self, file_path: str, content: str) -> str:
        """Generate unique document ID"""
        # Use file path and content hash for uniqueness
        hash_input = f"{file_path}:{content[:1000]}"
        return hashlib.md5(hash_input.encode()).hexdigest()
    
    def _create_document(self, document_id: str, file_path: str, content: str,
                        document_type: DocumentType, source: DocumentSource,
                        metadata: Dict[str, Any]) -> Document:
        """Create document object"""
        
        if document_type == DocumentType.LEGAL_REGULATION:
            return LegalDocument(
                id=document_id,
                title=metadata.get('title', Path(file_path).stem),
                content=content,
                document_type=document_type,
                source=source,
                file_path=file_path,
                metadata=metadata
            )
        else:
            return Document(
                id=document_id,
                title=metadata.get('title', Path(file_path).stem),
                content=content,
                document_type=document_type,
                source=source,
                file_path=file_path,
                metadata=metadata
            )
    
    def _create_chunks(self, document: Document) -> List[DocumentChunk]:
        """Create chunks from document content"""
        chunks = []
        content = document.content
        
        # Split content into sentences first
        sentences = self._split_into_sentences(content)
        
        current_chunk = ""
        chunk_index = 0
        
        for sentence in sentences:
            # If adding this sentence would exceed chunk size, create a chunk
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                chunk = self._create_chunk(document, chunk_index, current_chunk.strip())
                chunks.append(chunk)
                chunk_index += 1
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = overlap_text + sentence
            else:
                current_chunk += sentence
        
        # Add the last chunk if it has content
        if current_chunk.strip():
            chunk = self._create_chunk(document, chunk_index, current_chunk.strip())
            chunks.append(chunk)
        
        return chunks
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        import re
        # Simple sentence splitting - can be improved with NLP libraries
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() + '.' for s in sentences if s.strip()]
    
    def _get_overlap_text(self, text: str) -> str:
        """Get overlap text from the end of current chunk"""
        if len(text) <= self.chunk_overlap:
            return text
        return text[-self.chunk_overlap:]
    
    def _create_chunk(self, document: Document, chunk_index: int, content: str) -> DocumentChunk:
        """Create a document chunk"""
        chunk_id = f"{document.id}_chunk_{chunk_index}"
        
        return DocumentChunk(
            id=chunk_id,
            document_id=document.id,
            chunk_index=chunk_index,
            content=content,
            metadata={
                "document_title": document.title,
                "document_type": document.document_type.value,
                "source": document.source.value,
                "chunk_size": len(content)
            }
        )
    
    def _extract_legal_metadata(self, content: str) -> Dict[str, Any]:
        """Extract legal-specific metadata from content"""
        metadata = {}
        
        # Extract law numbers (Greek format)
        import re
        law_patterns = [
            r'ΦΕΚ\s+(\d+/\d+/\d+)',
            r'Ν\.\s*(\d+/\d+)',
            r'Αριθμός\s+(\d+)',
            r'Α\.Π\.\s*(\d+)'
        ]
        
        for pattern in law_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                metadata['law_numbers'] = matches
                break
        
        # Extract dates
        date_patterns = [
            r'(\d{1,2}/\d{1,2}/\d{4})',
            r'(\d{4}-\d{2}-\d{2})'
        ]
        
        dates = []
        for pattern in date_patterns:
            dates.extend(re.findall(pattern, content))
        if dates:
            metadata['dates'] = dates
        
        # Extract applicable sectors
        sector_keywords = [
            'ξενοδοχεία', 'hotels', 'εστιατόρια', 'restaurants',
            'γυμναστήρια', 'gyms', 'σχολεία', 'schools',
            'γραφεία', 'offices', 'εργοστάσια', 'factories',
            'ναυτιλία', 'maritime', 'οικοδομές', 'construction'
        ]
        
        found_sectors = []
        content_lower = content.lower()
        for keyword in sector_keywords:
            if keyword in content_lower:
                found_sectors.append(keyword)
        
        if found_sectors:
            metadata['applicable_sectors'] = found_sectors
        
        # Extract equipment requirements
        equipment_keywords = [
            'πρώτες βοήθειες', 'first aid', 'απολυμαντικά', 'antiseptics',
            'επιδέσμους', 'bandages', 'αυτόματοι απινευστήρες', 'defibrillators',
            'πυροσβεστήρες', 'fire extinguishers', 'μάσκες', 'masks'
        ]
        
        found_equipment = []
        for keyword in equipment_keywords:
            if keyword in content_lower:
                found_equipment.append(keyword)
        
        if found_equipment:
            metadata['equipment_mentioned'] = found_equipment
        
        return metadata
    
    def process_url(self, url: str, document_type: DocumentType, 
                   source: DocumentSource, metadata: Dict[str, Any] = None) -> ProcessingResult:
        """Process document from URL"""
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # Save to temporary file
            temp_path = f"/tmp/temp_doc_{hashlib.md5(url.encode()).hexdigest()}"
            
            # Determine file extension from URL or content type
            if url.endswith('.pdf'):
                temp_path += '.pdf'
            elif url.endswith('.docx'):
                temp_path += '.docx'
            elif 'text/html' in response.headers.get('content-type', ''):
                temp_path += '.html'
            else:
                temp_path += '.txt'
            
            with open(temp_path, 'wb') as f:
                f.write(response.content)
            
            # Process the downloaded file
            result = self.process_document(temp_path, document_type, source, metadata)
            
            # Clean up temporary file
            os.unlink(temp_path)
            
            return result
            
        except Exception as e:
            return ProcessingResult(
                document_id="",
                chunks_created=0,
                processing_time=0,
                errors=[f"Error processing URL {url}: {str(e)}"]
            )
