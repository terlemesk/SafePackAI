#!/usr/bin/env python3
"""
SafePack AI Document Processor
Processes scraped documents for RAG system integration
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import hashlib
import logging
from dataclasses import dataclass, asdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DocumentChunk:
    """Document chunk for vector storage"""
    id: str
    document_id: str
    content: str
    chunk_index: int
    metadata: Dict[str, Any]
    hash: str
    
    def to_dict(self):
        return asdict(self)

class DocumentProcessor:
    """Processes documents for RAG system"""
    
    def __init__(self):
        self.data_dir = Path("data/scraped")
        self.processed_dir = Path("data/processed")
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
        # Chunking configuration
        self.chunk_size = 1000  # characters
        self.chunk_overlap = 200  # characters
        self.min_chunk_size = 100  # minimum chunk size
        
        # Content cleaning patterns
        self.cleanup_patterns = [
            (r'\s+', ' '),  # Multiple whitespace to single space
            (r'\n\s*\n', '\n'),  # Multiple newlines to single
            (r'[^\w\s\.,;:!?\-\(\)\[\]{}"\'«»]', ''),  # Remove special chars
        ]
        
        # Greek legal text patterns
        self.legal_patterns = {
            'fek_number': r'ΦΕΚ\s+(\d+/\d+/\d+)',
            'law_number': r'Ν\.\s*(\d+/\d+)',
            'article': r'Άρθρο\s+(\d+)',
            'paragraph': r'παράγραφος\s+(\d+)',
            'date': r'(\d{1,2}/\d{1,2}/\d{4})',
            'ministry': r'Υπουργείο\s+([Α-Ωα-ω\s]+)',
        }
    
    def process_documents(self, source_files: List[Path] = None) -> List[DocumentChunk]:
        """Process all scraped documents"""
        if source_files is None:
            source_files = list(self.data_dir.glob("*_documents_*.json"))
        
        all_chunks = []
        
        for file_path in source_files:
            logger.info(f"📄 Processing {file_path.name}")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    documents = json.load(f)
                
                chunks = self.process_document_batch(documents)
                all_chunks.extend(chunks)
                
                logger.info(f"✅ Processed {len(chunks)} chunks from {file_path.name}")
                
            except Exception as e:
                logger.error(f"❌ Error processing {file_path.name}: {e}")
        
        # Save processed chunks
        self.save_processed_chunks(all_chunks)
        
        logger.info(f"🎉 Total processed chunks: {len(all_chunks)}")
        return all_chunks
    
    def process_document_batch(self, documents: List[Dict[str, Any]]) -> List[DocumentChunk]:
        """Process a batch of documents"""
        chunks = []
        
        for doc in documents:
            try:
                doc_chunks = self.process_single_document(doc)
                chunks.extend(doc_chunks)
            except Exception as e:
                logger.error(f"Error processing document {doc.get('id', 'unknown')}: {e}")
        
        return chunks
    
    def process_single_document(self, document: Dict[str, Any]) -> List[DocumentChunk]:
        """Process a single document into chunks"""
        doc_id = document.get('id', '')
        content = document.get('content', '')
        metadata = document.get('metadata', {})
        
        if not content or len(content) < self.min_chunk_size:
            return []
        
        # Clean content
        cleaned_content = self.clean_content(content)
        
        # Extract legal metadata
        legal_metadata = self.extract_legal_metadata(cleaned_content)
        metadata.update(legal_metadata)
        
        # Chunk the content
        chunks = self.chunk_content(cleaned_content, doc_id, metadata)
        
        return chunks
    
    def clean_content(self, content: str) -> str:
        """Clean document content"""
        # Apply cleanup patterns
        for pattern, replacement in self.cleanup_patterns:
            content = re.sub(pattern, replacement, content)
        
        # Remove excessive whitespace
        content = ' '.join(content.split())
        
        return content.strip()
    
    def extract_legal_metadata(self, content: str) -> Dict[str, Any]:
        """Extract legal metadata from content"""
        metadata = {}
        
        for key, pattern in self.legal_patterns.items():
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                metadata[key] = matches[0] if len(matches) == 1 else matches
        
        # Extract safety-related keywords
        safety_keywords = [
            'πρώτες βοήθειες', 'ασφάλεια', 'εξοπλισμός', 'πυροσβεστήρας',
            'αυτόματοι απινευστήρες', 'επιδέσμους', 'απολυμαντικά',
            'μάσκες', 'προστατευτικός εξοπλισμός', 'υγειονομική ασφάλεια'
        ]
        
        found_keywords = []
        content_lower = content.lower()
        for keyword in safety_keywords:
            if keyword in content_lower:
                found_keywords.append(keyword)
        
        if found_keywords:
            metadata['safety_keywords'] = found_keywords
        
        return metadata
    
    def chunk_content(self, content: str, doc_id: str, metadata: Dict[str, Any]) -> List[DocumentChunk]:
        """Chunk content into smaller pieces"""
        chunks = []
        
        # Split content into sentences first
        sentences = self.split_into_sentences(content)
        
        current_chunk = ""
        chunk_index = 0
        
        for sentence in sentences:
            # Check if adding this sentence would exceed chunk size
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                # Save current chunk
                if len(current_chunk.strip()) >= self.min_chunk_size:
                    chunk = self.create_chunk(current_chunk, doc_id, chunk_index, metadata)
                    chunks.append(chunk)
                    chunk_index += 1
                
                # Start new chunk with overlap
                overlap_text = self.get_overlap_text(current_chunk)
                current_chunk = overlap_text + sentence
            else:
                current_chunk += sentence
        
        # Add final chunk
        if len(current_chunk.strip()) >= self.min_chunk_size:
            chunk = self.create_chunk(current_chunk, doc_id, chunk_index, metadata)
            chunks.append(chunk)
        
        return chunks
    
    def split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Greek sentence endings
        sentence_endings = r'[.!?;]\s+'
        sentences = re.split(sentence_endings, text)
        
        # Add back the punctuation
        result = []
        for i, sentence in enumerate(sentences):
            if sentence.strip():
                # Add appropriate punctuation
                if i < len(sentences) - 1:
                    sentence += '. '
                result.append(sentence)
        
        return result
    
    def get_overlap_text(self, text: str) -> str:
        """Get overlap text from the end of the current chunk"""
        if len(text) <= self.chunk_overlap:
            return text
        
        # Get the last chunk_overlap characters
        overlap = text[-self.chunk_overlap:]
        
        # Try to break at sentence boundary
        sentences = self.split_into_sentences(overlap)
        if len(sentences) > 1:
            return sentences[-1] + " "
        
        return overlap
    
    def create_chunk(self, content: str, doc_id: str, chunk_index: int, metadata: Dict[str, Any]) -> DocumentChunk:
        """Create a document chunk"""
        chunk_id = f"{doc_id}_chunk_{chunk_index}"
        content_hash = hashlib.md5(content.encode()).hexdigest()
        
        return DocumentChunk(
            id=chunk_id,
            document_id=doc_id,
            content=content.strip(),
            chunk_index=chunk_index,
            metadata=metadata.copy(),
            hash=content_hash
        )
    
    def save_processed_chunks(self, chunks: List[DocumentChunk]):
        """Save processed chunks to files"""
        try:
            # Save by source
            sources = {}
            for chunk in chunks:
                source = chunk.metadata.get('source', 'unknown')
                if source not in sources:
                    sources[source] = []
                sources[source].append(chunk.to_dict())
            
            for source, source_chunks in sources.items():
                filename = f"{source}_chunks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                file_path = self.processed_dir / filename
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(source_chunks, f, ensure_ascii=False, indent=2)
                
                logger.info(f"💾 Saved {len(source_chunks)} {source} chunks to {file_path}")
            
            # Save combined file
            all_chunks = [chunk.to_dict() for chunk in chunks]
            combined_file = self.processed_dir / f"all_chunks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(combined_file, 'w', encoding='utf-8') as f:
                json.dump(all_chunks, f, ensure_ascii=False, indent=2)
            
            logger.info(f"💾 Saved {len(all_chunks)} total chunks to {combined_file}")
            
        except Exception as e:
            logger.error(f"Error saving processed chunks: {e}")
    
    def get_document_statistics(self, chunks: List[DocumentChunk]) -> Dict[str, Any]:
        """Get statistics about processed documents"""
        stats = {
            'total_chunks': len(chunks),
            'sources': {},
            'total_content_length': 0,
            'average_chunk_size': 0,
            'legal_metadata_found': 0
        }
        
        for chunk in chunks:
            source = chunk.metadata.get('source', 'unknown')
            if source not in stats['sources']:
                stats['sources'][source] = 0
            stats['sources'][source] += 1
            
            stats['total_content_length'] += len(chunk.content)
            
            if any(key in chunk.metadata for key in self.legal_patterns.keys()):
                stats['legal_metadata_found'] += 1
        
        if chunks:
            stats['average_chunk_size'] = stats['total_content_length'] / len(chunks)
        
        return stats

def main():
    """Main function to process documents"""
    print("🔄 SafePack AI Document Processor")
    print("=" * 50)
    
    processor = DocumentProcessor()
    
    # Process all scraped documents
    chunks = processor.process_documents()
    
    # Get statistics
    stats = processor.get_document_statistics(chunks)
    
    print("\n📊 PROCESSING STATISTICS")
    print("=" * 50)
    print(f"✅ Total chunks: {stats['total_chunks']}")
    print(f"📄 Sources: {list(stats['sources'].keys())}")
    for source, count in stats['sources'].items():
        print(f"   • {source}: {count} chunks")
    print(f"📏 Average chunk size: {stats['average_chunk_size']:.0f} characters")
    print(f"⚖️ Legal metadata found: {stats['legal_metadata_found']} chunks")
    
    return chunks

if __name__ == "__main__":
    chunks = main()
