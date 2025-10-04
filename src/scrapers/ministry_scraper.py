"""
Scraper for Greek Ministry websites (Health, Labor, etc.)
"""

import asyncio
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper


class MinistryScraper(BaseScraper):
    """Scraper for Greek Ministry websites"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ministry_urls = {
            "health": "https://www.moh.gov.gr",
            "labor": "https://www.ypakp.gr",
            "education": "https://www.minedu.gov.gr",
            "tourism": "https://www.mintour.gov.gr"
        }
        
    def get_source_name(self) -> str:
        return "ministry"
    
    async def scrape_documents(self, 
                             ministries: List[str] = None,
                             keywords: List[str] = None,
                             max_documents: int = 100) -> List[Dict[str, Any]]:
        """
        Scrape documents from Greek Ministry websites
        
        Args:
            ministries: List of ministries to scrape (health, labor, education, tourism)
            keywords: List of keywords to search for
            max_documents: Maximum number of documents to scrape
            
        Returns:
            List of document metadata
        """
        documents = []
        
        # Default ministries
        if not ministries:
            ministries = ["health", "labor"]
        
        # Default keywords for safety-related documents
        if not keywords:
            keywords = [
                "πρώτες βοήθειες",
                "ασφάλεια",
                "εξοπλισμός",
                "υγειονομική ασφάλεια",
                "ασφάλεια εργασίας",
                "πυροσβεστήρας",
                "αυτόματοι απινευστήρες",
                "επιδέσμους",
                "απολυμαντικά"
            ]
        
        # Scrape each ministry
        for ministry in ministries:
            if ministry in self.ministry_urls:
                try:
                    ministry_docs = await self._scrape_ministry(
                        ministry, keywords, max_documents // len(ministries)
                    )
                    documents.extend(ministry_docs)
                    
                    # Avoid overwhelming the server
                    await asyncio.sleep(3)
                    
                except Exception as e:
                    self.logger.error(f"Error scraping {ministry} ministry: {e}")
        
        # Remove duplicates and limit results
        unique_docs = self._remove_duplicates(documents)
        return unique_docs[:max_documents]
    
    async def _scrape_ministry(self, ministry: str, keywords: List[str], 
                             max_results: int) -> List[Dict[str, Any]]:
        """Scrape documents from a specific ministry"""
        documents = []
        base_url = self.ministry_urls[ministry]
        
        try:
            # Get the main page
            response = await self._make_request(base_url)
            if not response:
                return documents
            
            html_content = await response.text()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find relevant pages and documents
            relevant_links = self._find_relevant_links(soup, keywords, base_url)
            
            # Process each relevant link
            for link in relevant_links[:max_results]:
                doc_metadata = await self._process_ministry_page(link, ministry)
                if doc_metadata:
                    documents.append(doc_metadata)
            
        except Exception as e:
            self.logger.error(f"Error scraping {ministry} ministry: {e}")
        
        return documents
    
    def _find_relevant_links(self, soup: BeautifulSoup, keywords: List[str], 
                           base_url: str) -> List[str]:
        """Find links to relevant pages based on keywords"""
        relevant_links = []
        
        # Get all links
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link.get('href')
            text = link.get_text().strip().lower()
            
            if not href or not text:
                continue
            
            # Convert relative URLs to absolute
            if href.startswith('/'):
                href = urljoin(base_url, href)
            
            # Check if link text contains any keywords
            for keyword in keywords:
                if keyword.lower() in text:
                    relevant_links.append(href)
                    break
        
        return list(set(relevant_links))  # Remove duplicates
    
    async def _process_ministry_page(self, url: str, ministry: str) -> Optional[Dict[str, Any]]:
        """Process individual ministry page"""
        try:
            response = await self._make_request(url)
            if not response:
                return None
            
            html_content = await response.text()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract page information
            title = self._extract_page_title(soup)
            content = self._extract_text_from_html(html_content)
            
            if not title or not content or len(content) < 100:
                return None
            
            # Extract metadata
            metadata = self._extract_metadata(content, url)
            
            # Add ministry-specific metadata
            metadata.update({
                "title": title,
                "content": content,
                "document_type": "guidance_document",
                "source": f"ministry_{ministry}",
                "ministry": ministry,
                "url": url,
                "publication_date": self._extract_publication_date(soup, content),
                "document_number": self._extract_document_number(content)
            })
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error processing ministry page {url}: {e}")
            return None
    
    def _extract_page_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page title"""
        # Try different selectors for title
        title_selectors = [
            'h1',
            '.page-title',
            '.content-title',
            'title'
        ]
        
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text().strip()
                if title and len(title) > 5:  # Avoid very short titles
                    return title
        
        return None
    
    def _extract_publication_date(self, soup: BeautifulSoup, content: str) -> Optional[str]:
        """Extract publication date"""
        # Try to find date in HTML
        date_selectors = [
            '.publication-date',
            '.date',
            '.meta-date',
            '.publish-date'
        ]
        
        for selector in date_selectors:
            element = soup.select_one(selector)
            if element:
                date_text = element.get_text().strip()
                if date_text:
                    return date_text
        
        # Try to extract from content
        date_patterns = [
            r'(\d{1,2}/\d{1,2}/\d{4})',
            r'(\d{4}-\d{2}-\d{2})',
            r'(\d{1,2}\s+\w+\s+\d{4})'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_document_number(self, content: str) -> Optional[str]:
        """Extract document number from content"""
        # Look for common document number patterns
        patterns = [
            r'Αριθμός[:\s]+(\d+)',
            r'Α\.Π\.\s*(\d+)',
            r'Πρωτόκολλο[:\s]+(\d+)',
            r'Αριθμός\s+Πρωτοκόλλου[:\s]+(\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _remove_duplicates(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate documents based on URL"""
        seen_urls = set()
        unique_docs = []
        
        for doc in documents:
            url = doc.get("url")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_docs.append(doc)
        
        return unique_docs
    
    async def scrape_health_ministry(self, max_documents: int = 50) -> List[Dict[str, Any]]:
        """Scrape documents specifically from Health Ministry"""
        health_keywords = [
            "πρώτες βοήθειες",
            "υγειονομική ασφάλεια",
            "απολυμαντικά",
            "μάσκες",
            "γιατρικά εργαλεία",
            "ασφάλεια υγείας"
        ]
        
        return await self.scrape_documents(
            ministries=["health"],
            keywords=health_keywords,
            max_documents=max_documents
        )
    
    async def scrape_labor_ministry(self, max_documents: int = 50) -> List[Dict[str, Any]]:
        """Scrape documents specifically from Labor Ministry"""
        labor_keywords = [
            "ασφάλεια εργασίας",
            "εξοπλισμός ασφαλείας",
            "πυροσβεστήρας",
            "αυτόματοι απινευστήρες",
            "προστατευτικά μέσα",
            "ασφάλεια εργαζομένων"
        ]
        
        return await self.scrape_documents(
            ministries=["labor"],
            keywords=labor_keywords,
            max_documents=max_documents
        )
    
    async def scrape_tourism_ministry(self, max_documents: int = 30) -> List[Dict[str, Any]]:
        """Scrape documents specifically from Tourism Ministry"""
        tourism_keywords = [
            "ασφάλεια ξενοδοχείων",
            "πρώτες βοήθειες τουρισμός",
            "ασφάλεια επισκεπτών",
            "εξοπλισμός ξενοδοχείου",
            "ασφάλεια πισίνας",
            "τουριστική ασφάλεια"
        ]
        
        return await self.scrape_documents(
            ministries=["tourism"],
            keywords=tourism_keywords,
            max_documents=max_documents
        )
