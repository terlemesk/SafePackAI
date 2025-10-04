"""
Base scraper class for legal document scraping
"""

import asyncio
import aiohttp
import time
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from pathlib import Path
import logging


class BaseScraper(ABC):
    """Base class for all scrapers"""
    
    def __init__(self, delay: float = 1.0, max_concurrent: int = 5, user_agent: str = "SafePack-AI-Bot/1.0"):
        self.delay = delay
        self.max_concurrent = max_concurrent
        self.user_agent = user_agent
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Rate limiting
        self.last_request_time = 0
        self.semaphore = asyncio.Semaphore(max_concurrent)
    
    async def __aenter__(self):
        """Async context manager entry"""
        headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'el-GR,el;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        timeout = aiohttp.ClientTimeout(total=30, connect=10)
        self.session = aiohttp.ClientSession(
            headers=headers,
            timeout=timeout,
            connector=aiohttp.TCPConnector(limit=100, limit_per_host=10)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.delay:
            await asyncio.sleep(self.delay - time_since_last)
        
        self.last_request_time = time.time()
    
    async def _make_request(self, url: str, **kwargs) -> Optional[aiohttp.ClientResponse]:
        """Make HTTP request with rate limiting and error handling"""
        async with self.semaphore:
            await self._rate_limit()
            
            try:
                async with self.session.get(url, **kwargs) as response:
                    if response.status == 200:
                        return response
                    else:
                        self.logger.warning(f"HTTP {response.status} for {url}")
                        return None
            except Exception as e:
                self.logger.error(f"Request failed for {url}: {e}")
                return None
    
    async def _download_file(self, url: str, file_path: Path) -> bool:
        """Download file from URL"""
        try:
            response = await self._make_request(url)
            if response:
                file_path.parent.mkdir(parents=True, exist_ok=True)
                async with response.content.iter_chunked(8192) as chunk:
                    with open(file_path, 'wb') as f:
                        async for data in chunk:
                            f.write(data)
                return True
        except Exception as e:
            self.logger.error(f"Download failed for {url}: {e}")
        return False
    
    @abstractmethod
    async def scrape_documents(self, **kwargs) -> List[Dict[str, Any]]:
        """
        Scrape documents from the source
        
        Returns:
            List of document metadata dictionaries
        """
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Get the name of the source"""
        pass
    
    def _extract_text_from_html(self, html_content: str) -> str:
        """Extract text content from HTML"""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
        except Exception as e:
            self.logger.error(f"HTML parsing failed: {e}")
            return html_content
    
    def _extract_metadata(self, content: str, url: str) -> Dict[str, Any]:
        """Extract metadata from document content"""
        metadata = {
            "url": url,
            "source": self.get_source_name(),
            "scraped_at": time.time(),
            "content_length": len(content)
        }
        
        # Extract common patterns
        import re
        
        # Extract dates
        date_patterns = [
            r'(\d{1,2}/\d{1,2}/\d{4})',
            r'(\d{4}-\d{2}-\d{2})',
            r'(\d{1,2}\s+\w+\s+\d{4})'
        ]
        
        dates = []
        for pattern in date_patterns:
            dates.extend(re.findall(pattern, content, re.IGNORECASE))
        if dates:
            metadata["dates"] = dates
        
        # Extract law numbers
        law_patterns = [
            r'ΦΕΚ\s+(\d+/\d+/\d+)',
            r'Ν\.\s*(\d+/\d+)',
            r'Αριθμός\s+(\d+)',
            r'Α\.Π\.\s*(\d+)'
        ]
        
        laws = []
        for pattern in law_patterns:
            laws.extend(re.findall(pattern, content, re.IGNORECASE))
        if laws:
            metadata["law_numbers"] = laws
        
        # Extract keywords
        keywords = [
            'πρώτες βοήθειες', 'first aid', 'ασφάλεια', 'safety',
            'εξοπλισμός', 'equipment', 'πυροσβεστήρας', 'fire extinguisher',
            'αυτόματοι απινευστήρες', 'defibrillator', 'επιδέσμους', 'bandages'
        ]
        
        found_keywords = []
        content_lower = content.lower()
        for keyword in keywords:
            if keyword in content_lower:
                found_keywords.append(keyword)
        
        if found_keywords:
            metadata["keywords"] = found_keywords
        
        return metadata
