"""
Scraper for Greek Government Gazette (ΦΕΚ) documents
"""

import asyncio
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper


class FEKScraper(BaseScraper):
    """Scraper for ΦΕΚ (Greek Government Gazette) documents"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.base_url = "https://www.et.gr"
        self.search_url = "https://www.et.gr/api/GetPublications"
        
    def get_source_name(self) -> str:
        return "fek"
    
    async def scrape_documents(self, 
                             start_date: Optional[str] = None,
                             end_date: Optional[str] = None,
                             keywords: List[str] = None,
                             max_documents: int = 100) -> List[Dict[str, Any]]:
        """
        Scrape ΦΕΚ documents
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            keywords: List of keywords to search for
            max_documents: Maximum number of documents to scrape
            
        Returns:
            List of document metadata
        """
        documents = []
        
        # Default keywords for safety-related documents
        if not keywords:
            keywords = [
                "πρώτες βοήθειες",
                "ασφάλεια",
                "εξοπλισμός",
                "πυροσβεστήρας",
                "αυτόματοι απινευστήρες",
                "επιδέσμους",
                "απολυμαντικά",
                "μάσκες",
                "ασφάλεια εργασίας",
                "υγειονομική ασφάλεια"
            ]
        
        # Search for documents with each keyword
        for keyword in keywords:
            try:
                keyword_docs = await self._search_by_keyword(
                    keyword, start_date, end_date, max_documents // len(keywords)
                )
                documents.extend(keyword_docs)
                
                # Avoid overwhelming the server
                await asyncio.sleep(2)
                
            except Exception as e:
                self.logger.error(f"Error searching for keyword '{keyword}': {e}")
        
        # Remove duplicates and limit results
        unique_docs = self._remove_duplicates(documents)
        return unique_docs[:max_documents]
    
    async def _search_by_keyword(self, keyword: str, start_date: Optional[str], 
                               end_date: Optional[str], max_results: int) -> List[Dict[str, Any]]:
        """Search for documents by keyword"""
        documents = []
        
        try:
            # Prepare search parameters
            search_params = {
                "searchText": keyword,
                "publicationType": "FEK",
                "pageSize": min(max_results, 50),
                "pageNumber": 1
            }
            
            if start_date:
                search_params["startDate"] = start_date
            if end_date:
                search_params["endDate"] = end_date
            
            # Make search request
            response = await self._make_request(self.search_url, params=search_params)
            if not response:
                return documents
            
            # Parse JSON response
            data = await response.json()
            
            if "publications" in data:
                for pub in data["publications"]:
                    doc_metadata = await self._extract_document_metadata(pub)
                    if doc_metadata:
                        documents.append(doc_metadata)
            
        except Exception as e:
            self.logger.error(f"Error in keyword search for '{keyword}': {e}")
        
        return documents
    
    async def _extract_document_metadata(self, publication: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract metadata from publication data"""
        try:
            # Extract basic information
            doc_id = publication.get("id")
            title = publication.get("title", "")
            publication_date = publication.get("publicationDate", "")
            issue_number = publication.get("issueNumber", "")
            
            # Get document URL
            doc_url = publication.get("url")
            if not doc_url:
                return None
            
            # Download and process document content
            content = await self._download_document_content(doc_url)
            if not content:
                return None
            
            # Extract metadata
            metadata = self._extract_metadata(content, doc_url)
            
            # Add ΦΕΚ-specific metadata
            metadata.update({
                "document_id": doc_id,
                "title": title,
                "publication_date": publication_date,
                "issue_number": issue_number,
                "fek_number": self._extract_fek_number(title, content),
                "content": content,
                "document_type": "legal_regulation",
                "source": "fek"
            })
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error extracting document metadata: {e}")
            return None
    
    async def _download_document_content(self, doc_url: str) -> Optional[str]:
        """Download and extract content from document URL"""
        try:
            response = await self._make_request(doc_url)
            if not response:
                return None
            
            # Check if it's a PDF or HTML
            content_type = response.headers.get('content-type', '').lower()
            
            if 'pdf' in content_type:
                # For PDFs, we would need to extract text
                # For now, return a placeholder
                return f"PDF document from {doc_url}"
            else:
                # HTML content
                html_content = await response.text()
                return self._extract_text_from_html(html_content)
                
        except Exception as e:
            self.logger.error(f"Error downloading document content from {doc_url}: {e}")
            return None
    
    def _extract_fek_number(self, title: str, content: str) -> Optional[str]:
        """Extract ΦΕΚ number from title or content"""
        # Look for ΦΕΚ number patterns
        patterns = [
            r'ΦΕΚ\s+(\d+/\d+/\d+)',
            r'Φ\.Ε\.Κ\.\s+(\d+/\d+/\d+)',
            r'(\d+/\d+/\d+)\s*ΦΕΚ'
        ]
        
        # Search in title first
        for pattern in patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Search in content
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _remove_duplicates(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate documents based on document ID"""
        seen_ids = set()
        unique_docs = []
        
        for doc in documents:
            doc_id = doc.get("document_id")
            if doc_id and doc_id not in seen_ids:
                seen_ids.add(doc_id)
                unique_docs.append(doc)
        
        return unique_docs
    
    async def scrape_recent_documents(self, days: int = 30) -> List[Dict[str, Any]]:
        """Scrape recent ΦΕΚ documents from the last N days"""
        from datetime import datetime, timedelta
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return await self.scrape_documents(
            start_date=start_date.strftime("%Y-%m-%d"),
            end_date=end_date.strftime("%Y-%m-%d"),
            max_documents=50
        )
    
    async def scrape_by_fek_number(self, fek_number: str) -> Optional[Dict[str, Any]]:
        """Scrape specific ΦΕΚ document by number"""
        try:
            # Search for the specific ΦΕΚ number
            search_params = {
                "searchText": f"ΦΕΚ {fek_number}",
                "publicationType": "FEK",
                "pageSize": 10,
                "pageNumber": 1
            }
            
            response = await self._make_request(self.search_url, params=search_params)
            if not response:
                return None
            
            data = await response.json()
            
            if "publications" in data and data["publications"]:
                # Find exact match
                for pub in data["publications"]:
                    title = pub.get("title", "")
                    if fek_number in title:
                        return await self._extract_document_metadata(pub)
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error scraping ΦΕΚ {fek_number}: {e}")
            return None
