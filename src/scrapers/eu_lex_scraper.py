"""
Scraper for EU Legal Database (EUR-Lex) documents
"""

import asyncio
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper


class EULexScraper(BaseScraper):
    """Scraper for EUR-Lex (EU Legal Database) documents"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.base_url = "https://eur-lex.europa.eu"
        self.search_url = "https://eur-lex.europa.eu/search.html"
        
    def get_source_name(self) -> str:
        return "eu_lex"
    
    async def scrape_documents(self, 
                             keywords: List[str] = None,
                             document_types: List[str] = None,
                             max_documents: int = 100) -> List[Dict[str, Any]]:
        """
        Scrape EUR-Lex documents
        
        Args:
            keywords: List of keywords to search for
            document_types: List of document types (directive, regulation, decision)
            max_documents: Maximum number of documents to scrape
            
        Returns:
            List of document metadata
        """
        documents = []
        
        # Default keywords for safety-related documents
        if not keywords:
            keywords = [
                "first aid",
                "safety equipment",
                "workplace safety",
                "health and safety",
                "emergency equipment",
                "fire safety",
                "defibrillator",
                "safety standards",
                "occupational safety",
                "medical devices"
            ]
        
        # Default document types
        if not document_types:
            document_types = ["directive", "regulation", "decision"]
        
        # Search for documents with each keyword and type combination
        for keyword in keywords:
            for doc_type in document_types:
                try:
                    type_docs = await self._search_by_keyword_and_type(
                        keyword, doc_type, max_documents // (len(keywords) * len(document_types))
                    )
                    documents.extend(type_docs)
                    
                    # Avoid overwhelming the server
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    self.logger.error(f"Error searching for '{keyword}' in {doc_type}: {e}")
        
        # Remove duplicates and limit results
        unique_docs = self._remove_duplicates(documents)
        return unique_docs[:max_documents]
    
    async def _search_by_keyword_and_type(self, keyword: str, doc_type: str, 
                                        max_results: int) -> List[Dict[str, Any]]:
        """Search for documents by keyword and type"""
        documents = []
        
        try:
            # Prepare search parameters for EUR-Lex
            search_params = {
                "qid": "1700000000000",  # Search ID
                "text": keyword,
                "type": doc_type,
                "lang": "en",
                "page": 1,
                "pageSize": min(max_results, 20)
            }
            
            # Make search request
            response = await self._make_request(self.search_url, params=search_params)
            if not response:
                return documents
            
            # Parse HTML response
            html_content = await response.text()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract document links
            doc_links = self._extract_document_links(soup)
            
            # Process each document
            for link in doc_links[:max_results]:
                doc_metadata = await self._process_document_link(link, keyword, doc_type)
                if doc_metadata:
                    documents.append(doc_metadata)
            
        except Exception as e:
            self.logger.error(f"Error in keyword/type search for '{keyword}' in {doc_type}: {e}")
        
        return documents
    
    def _extract_document_links(self, soup: BeautifulSoup) -> List[str]:
        """Extract document links from search results page"""
        links = []
        
        # Look for document links in search results
        # EUR-Lex uses specific CSS classes for document links
        link_selectors = [
            'a[href*="/legal-content/"]',
            'a[href*="/eli/"]',
            '.search-result a',
            '.document-link'
        ]
        
        for selector in link_selectors:
            elements = soup.select(selector)
            for element in elements:
                href = element.get('href')
                if href:
                    # Convert relative URLs to absolute
                    if href.startswith('/'):
                        href = urljoin(self.base_url, href)
                    links.append(href)
        
        return list(set(links))  # Remove duplicates
    
    async def _process_document_link(self, doc_url: str, keyword: str, doc_type: str) -> Optional[Dict[str, Any]]:
        """Process individual document link"""
        try:
            response = await self._make_request(doc_url)
            if not response:
                return None
            
            html_content = await response.text()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract document information
            title = self._extract_title(soup)
            content = self._extract_text_from_html(html_content)
            
            if not title or not content:
                return None
            
            # Extract metadata
            metadata = self._extract_metadata(content, doc_url)
            
            # Add EUR-Lex specific metadata
            metadata.update({
                "title": title,
                "content": content,
                "document_type": "legal_regulation",
                "source": "eu_lex",
                "eu_document_type": doc_type,
                "search_keyword": keyword,
                "celex_number": self._extract_celex_number(doc_url, content),
                "directive_number": self._extract_directive_number(content),
                "publication_date": self._extract_publication_date(soup, content)
            })
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error processing document {doc_url}: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract document title"""
        # Try different selectors for title
        title_selectors = [
            'h1.document-title',
            'h1',
            '.document-title',
            'title'
        ]
        
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text().strip()
                if title and len(title) > 10:  # Avoid very short titles
                    return title
        
        return None
    
    def _extract_celex_number(self, url: str, content: str) -> Optional[str]:
        """Extract CELEX number from URL or content"""
        # Try to extract from URL first
        celex_match = re.search(r'(\d{4}:\d{4}:\w+)', url)
        if celex_match:
            return celex_match.group(1)
        
        # Try to extract from content
        celex_patterns = [
            r'CELEX[:\s]+(\d{4}:\d{4}:\w+)',
            r'(\d{4}:\d{4}:\w+)',
            r'CELEX[:\s]+(\d{4}:\d{4})'
        ]
        
        for pattern in celex_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_directive_number(self, content: str) -> Optional[str]:
        """Extract directive number from content"""
        directive_patterns = [
            r'Directive\s+(\d{4}/\d{2,4}/EU)',
            r'Directive\s+(\d{4}/\d{2,4})',
            r'(\d{4}/\d{2,4}/EU)',
            r'(\d{4}/\d{2,4})'
        ]
        
        for pattern in directive_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_publication_date(self, soup: BeautifulSoup, content: str) -> Optional[str]:
        """Extract publication date"""
        # Try to find date in HTML
        date_selectors = [
            '.publication-date',
            '.date',
            '.meta-date'
        ]
        
        for selector in date_selectors:
            element = soup.select_one(selector)
            if element:
                date_text = element.get_text().strip()
                if date_text:
                    return date_text
        
        # Try to extract from content
        date_patterns = [
            r'(\d{1,2}\s+\w+\s+\d{4})',
            r'(\d{4}-\d{2}-\d{2})',
            r'(\d{1,2}/\d{1,2}/\d{4})'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        
        return None
    
    def _remove_duplicates(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate documents based on CELEX number or URL"""
        seen_identifiers = set()
        unique_docs = []
        
        for doc in documents:
            # Use CELEX number as primary identifier, fallback to URL
            identifier = doc.get("celex_number") or doc.get("url")
            if identifier and identifier not in seen_identifiers:
                seen_identifiers.add(identifier)
                unique_docs.append(doc)
        
        return unique_docs
    
    async def scrape_directive(self, directive_number: str) -> Optional[Dict[str, Any]]:
        """Scrape specific EU directive by number"""
        try:
            # Search for the specific directive
            search_params = {
                "qid": "1700000000000",
                "text": f"Directive {directive_number}",
                "type": "directive",
                "lang": "en"
            }
            
            response = await self._make_request(self.search_url, params=search_params)
            if not response:
                return None
            
            html_content = await response.text()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find the specific directive
            doc_links = self._extract_document_links(soup)
            
            for link in doc_links:
                if directive_number in link:
                    return await self._process_document_link(link, directive_number, "directive")
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error scraping directive {directive_number}: {e}")
            return None
    
    async def scrape_recent_directives(self, max_documents: int = 20) -> List[Dict[str, Any]]:
        """Scrape recent EU directives related to safety"""
        safety_keywords = [
            "workplace safety",
            "health and safety",
            "first aid",
            "emergency equipment",
            "safety equipment"
        ]
        
        return await self.scrape_documents(
            keywords=safety_keywords,
            document_types=["directive"],
            max_documents=max_documents
        )
