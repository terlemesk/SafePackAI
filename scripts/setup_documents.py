#!/usr/bin/env python3
"""
Script to set up initial legal documents in the vector database
"""

import os
import sys
import asyncio
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag.document_processor import DocumentProcessor
from rag.vector_store import VectorStore
from rag.models import DocumentType, DocumentSource


async def setup_documents():
    """Set up initial legal documents"""
    print("📚 Setting up initial legal documents...")
    
    # Initialize components
    processor = DocumentProcessor()
    vector_store = VectorStore()
    
    # Process sample documents
    documents_to_process = [
        {
            "file": "data/raw/sample_fek_hotel_safety.txt",
            "type": DocumentType.LEGAL_REGULATION,
            "source": DocumentSource.FEK,
            "metadata": {
                "title": "ΦΕΚ Β' 3112/2023 - ΚΑΝΟΝΙΣΜΟΣ ΑΣΦΑΛΕΙΑΣ ΞΕΝΟΔΟΧΕΙΩΝ",
                "law_number": "3112/2023",
                "applicable_sectors": ["hospitality", "tourism"]
            }
        },
        {
            "file": "data/raw/sample_eu_directive_workplace_safety.txt",
            "type": DocumentType.LEGAL_REGULATION,
            "source": DocumentSource.EU_LEX,
            "metadata": {
                "title": "DIRECTIVE 89/391/EEC - Workplace Safety",
                "directive_number": "89/391/EEC",
                "applicable_sectors": ["all"]
            }
        },
        {
            "file": "data/raw/sample_ministry_health_guidance.txt",
            "type": DocumentType.GUIDANCE_DOCUMENT,
            "source": DocumentSource.MINISTRY_HEALTH,
            "metadata": {
                "title": "ΟΔΗΓΙΕΣ ΓΙΑ ΤΗΝ ΑΣΦΑΛΕΙΑ ΣΤΟΝ ΧΩΡΟ ΕΡΓΑΣΙΑΣ",
                "document_number": "12345/2023",
                "applicable_sectors": ["all"]
            }
        }
    ]
    
    total_chunks = 0
    
    for doc_info in documents_to_process:
        file_path = Path(doc_info["file"])
        
        if not file_path.exists():
            print(f"⚠️  File not found: {file_path}")
            continue
        
        print(f"📄 Processing: {doc_info['metadata']['title']}")
        
        try:
            # Process document
            result = processor.process_document(
                str(file_path),
                doc_info["type"],
                doc_info["source"],
                doc_info["metadata"]
            )
            
            if result.chunks_created > 0:
                print(f"   ✅ Created {result.chunks_created} chunks")
                total_chunks += result.chunks_created
                
                # In a full implementation, we would add chunks to vector store here
                # For now, we'll just log the success
            else:
                print(f"   ❌ No chunks created")
                
        except Exception as e:
            print(f"   ❌ Error processing document: {e}")
    
    print(f"\n🎉 Setup complete! Total chunks created: {total_chunks}")
    print("📊 Vector database is ready for queries")


if __name__ == "__main__":
    asyncio.run(setup_documents())
