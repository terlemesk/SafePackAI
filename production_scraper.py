#!/usr/bin/env python3
"""
SafePack AI Production Scraper
Comprehensive scraper for Greek safety regulations and EU directives
"""

import asyncio
import aiohttp
import json
import time
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import hashlib
import logging
from dataclasses import dataclass, asdict
from urllib.parse import urljoin, urlparse, parse_qs
import xml.etree.ElementTree as ET

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)

@dataclass
class Document:
    """Document data structure"""
    id: str
    title: str
    url: str
    source: str
    content: str
    metadata: Dict[str, Any]
    scraped_at: str
    last_updated: str
    hash: str
    language: str = "el"
    document_type: str = "legal"
    
    def to_dict(self):
        return asdict(self)

class ProductionScraper:
    """Production-grade scraper for Greek safety regulations"""
    
    def __init__(self):
        self.session = None
        self.data_dir = Path("data/scraped")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
        # Source configurations
        self.sources = {
            'fek': {
                'base_url': 'https://www.et.gr',
                'search_url': 'https://www.et.gr/api/GetPublications',
                'keywords': [
                    'πρώτες βοήθειες', 'ασφάλεια εργασίας', 'εξοπλισμός ασφαλείας',
                    'πυροσβεστήρας', 'υγειονομική ασφάλεια', 'αυτόματοι απινευστήρες',
                    'επιδέσμους', 'απολυμαντικά', 'μάσκες', 'προστατευτικός εξοπλισμός',
                    'ασφάλεια ξενοδοχείων', 'ασφάλεια εστιατορίων', 'ασφάλεια γραφείων'
                ]
            },
            'eur_lex': {
                'base_url': 'https://eur-lex.europa.eu',
                'search_url': 'https://eur-lex.europa.eu/search.html',
                'keywords': [
                    'workplace safety', 'first aid', 'safety equipment',
                    'health and safety', 'fire safety', 'emergency equipment',
                    'protective equipment', 'safety at work'
                ]
            },
            'ministry_health': {
                'base_url': 'https://www.moh.gov.gr',
                'search_url': 'https://www.moh.gov.gr/search',
                'keywords': [
                    'πρώτες βοήθειες', 'υγειονομική ασφάλεια', 'εξοπλισμός',
                    'προστασία υγείας', 'ασφάλεια εργασίας'
                ]
            },
            'ministry_labor': {
                'base_url': 'https://www.ypakp.gr',
                'search_url': 'https://www.ypakp.gr/search',
                'keywords': [
                    'ασφάλεια εργασίας', 'εξοπλισμός ασφαλείας', 'πρώτες βοήθειες',
                    'προστατευτικός εξοπλισμός', 'υγειονομική ασφάλεια'
                ]
            },
            'efka': {
                'base_url': 'https://www.efka.gov.gr',
                'search_url': 'https://www.efka.gov.gr/search',
                'keywords': [
                    'ασφάλεια εργασίας', 'εξοπλισμός ασφαλείας', 'πρώτες βοήθειες'
                ]
            }
        }
        
        # Rate limiting
        self.request_delays = {
            'fek': 2.0,
            'eur_lex': 3.0,
            'ministry_health': 1.5,
            'ministry_labor': 1.5,
            'efka': 1.5
        }
        
        # Document tracking
        self.processed_documents: Set[str] = set()
        self.load_processed_documents()
    
    async def __aenter__(self):
        """Initialize async session with proper headers"""
        headers = {
            'User-Agent': 'SafePack-AI-Bot/1.0 (Legal Research Bot; +https://safepack.ai)',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'el-GR,el;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache'
        }
        
        timeout = aiohttp.ClientTimeout(total=60, connect=15)
        connector = aiohttp.TCPConnector(
            limit=100,
            limit_per_host=10,
            ttl_dns_cache=300,
            use_dns_cache=True
        )
        
        self.session = aiohttp.ClientSession(
            headers=headers,
            timeout=timeout,
            connector=connector
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Close session and save processed documents"""
        if self.session:
            await self.session.close()
        self.save_processed_documents()
    
    def load_processed_documents(self):
        """Load previously processed document IDs"""
        processed_file = self.data_dir / "processed_documents.json"
        if processed_file.exists():
            try:
                with open(processed_file, 'r') as f:
                    self.processed_documents = set(json.load(f))
                self.logger.info(f"Loaded {len(self.processed_documents)} processed documents")
            except Exception as e:
                self.logger.error(f"Error loading processed documents: {e}")
    
    def save_processed_documents(self):
        """Save processed document IDs"""
        processed_file = self.data_dir / "processed_documents.json"
        try:
            with open(processed_file, 'w') as f:
                json.dump(list(self.processed_documents), f)
        except Exception as e:
            self.logger.error(f"Error saving processed documents: {e}")
    
    async def scrape_all_sources(self, max_docs_per_source: int = 20) -> List[Document]:
        """Scrape all configured sources"""
        all_documents = []
        
        self.logger.info("🚀 Starting comprehensive scraping of all sources")
        
        # Scrape each source
        for source_name, config in self.sources.items():
            try:
                self.logger.info(f"📄 Scraping {source_name.upper()}")
                documents = await self.scrape_source(source_name, max_docs_per_source)
                all_documents.extend(documents)
                self.logger.info(f"✅ {source_name}: {len(documents)} documents")
                
                # Rate limiting between sources
                await asyncio.sleep(self.request_delays.get(source_name, 2.0))
                
            except Exception as e:
                self.logger.error(f"❌ Error scraping {source_name}: {e}")
        
        # Remove duplicates and save
        unique_documents = self._remove_duplicates(all_documents)
        await self.save_documents(unique_documents)
        
        self.logger.info(f"🎉 Scraping complete: {len(unique_documents)} unique documents")
        return unique_documents
    
    async def scrape_source(self, source_name: str, max_docs: int) -> List[Document]:
        """Scrape a specific source"""
        config = self.sources[source_name]
        documents = []
        
        for keyword in config['keywords']:
            try:
                if source_name == 'fek':
                    docs = await self.scrape_fek_documents(keyword, max_docs // len(config['keywords']))
                elif source_name == 'eur_lex':
                    docs = await self.scrape_eur_lex_documents(keyword, max_docs // len(config['keywords']))
                elif source_name.startswith('ministry'):
                    docs = await self.scrape_ministry_documents(source_name, keyword, max_docs // len(config['keywords']))
                else:
                    docs = await self.scrape_generic_documents(source_name, keyword, max_docs // len(config['keywords']))
                
                documents.extend(docs)
                await asyncio.sleep(self.request_delays.get(source_name, 2.0))
                
            except Exception as e:
                self.logger.error(f"Error scraping {source_name} for '{keyword}': {e}")
        
        return documents[:max_docs]
    
    async def scrape_fek_documents(self, keyword: str, max_docs: int) -> List[Document]:
        """Scrape ΦΕΚ documents from et.gr"""
        documents = []
        
        try:
            # Try multiple approaches for ET.gr
            search_urls = [
                "https://www.et.gr/api/GetPublications",
                "https://www.et.gr/index.php?option=com_et&view=publications&Itemid=54",
                "https://www.et.gr/search"
            ]
            
            for search_url in search_urls:
                try:
                    if "api" in search_url:
                        # API approach
                        search_params = {
                            'searchText': keyword,
                            'publicationType': 'FEK',
                            'pageSize': min(max_docs, 50),
                            'pageNumber': 1
                        }
                        
                        async with self.session.post(search_url, json=search_params) as response:
                            if response.status == 200:
                                data = await response.json()
                                if 'publications' in data:
                                    for pub in data['publications'][:max_docs]:
                                        doc = await self._process_fek_publication(pub, keyword)
                                        if doc and doc.id not in self.processed_documents:
                                            documents.append(doc)
                                            self.processed_documents.add(doc.id)
                                    break
                    else:
                        # Web scraping approach
                        params = {'q': keyword, 'type': 'fek'}
                        async with self.session.get(search_url, params=params) as response:
                            if response.status == 200:
                                html_content = await response.text()
                                docs = self._parse_fek_web_results(html_content, keyword)
                                for doc_data in docs[:max_docs]:
                                    doc = await self._process_fek_web_document(doc_data, keyword)
                                    if doc and doc.id not in self.processed_documents:
                                        documents.append(doc)
                                        self.processed_documents.add(doc.id)
                                if docs:
                                    break
                except Exception as e:
                    self.logger.warning(f"Failed to scrape from {search_url}: {e}")
                    continue
        
        except Exception as e:
            self.logger.error(f"Error scraping FEK documents for '{keyword}': {e}")
        
        return documents
    
    async def _process_fek_publication(self, pub_data: Dict[str, Any], keyword: str) -> Optional[Document]:
        """Process a single FEK publication"""
        try:
            doc_id = pub_data.get('id', '')
            title = pub_data.get('title', '')
            url = pub_data.get('url', '')
            publication_date = pub_data.get('publicationDate', '')
            
            if not doc_id or not title:
                return None
            
            # Download content
            content = await self._download_document_content(url)
            
            # Extract metadata
            metadata = {
                'fek_number': self._extract_fek_number(title),
                'publication_date': publication_date,
                'issue_number': pub_data.get('issueNumber', ''),
                'volume': pub_data.get('volume', ''),
                'page_number': pub_data.get('pageNumber', ''),
                'keyword': keyword,
                'content_length': len(content)
            }
            
            # Create document hash
            content_hash = hashlib.md5(f"{doc_id}{content}".encode()).hexdigest()
            
            return Document(
                id=f"fek_{doc_id}",
                title=title,
                url=url,
                source='fek',
                content=content,
                metadata=metadata,
                scraped_at=datetime.now().isoformat(),
                last_updated=publication_date,
                hash=content_hash,
                language='el',
                document_type='legal_regulation'
            )
        
        except Exception as e:
            self.logger.error(f"Error processing FEK publication: {e}")
            return None
    
    def _parse_fek_web_results(self, html_content: str, keyword: str) -> List[Dict[str, Any]]:
        """Parse FEK web search results"""
        documents = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Look for publication links
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                
                # Check if this looks like a ΦΕΚ document
                if 'fek' in href.lower() or 'φεκ' in text.lower() or keyword.lower() in text.lower():
                    doc_data = {
                        'title': text,
                        'url': href if href.startswith('http') else f"{self.base_url}{href}",
                        'keyword': keyword,
                        'source': 'fek'
                    }
                    documents.append(doc_data)
        
        except Exception as e:
            self.logger.error(f"Error parsing FEK web results: {e}")
        
        return documents
    
    async def _process_fek_web_document(self, doc_data: Dict[str, Any], keyword: str) -> Optional[Document]:
        """Process a single FEK web document"""
        try:
            title = doc_data.get('title', '')
            url = doc_data.get('url', '')
            
            if not title or not url:
                return None
            
            # Download content
            content = await self._download_document_content(url)
            
            # Extract metadata
            metadata = {
                'fek_number': self._extract_fek_number(title),
                'keyword': keyword,
                'content_length': len(content),
                'source': 'fek'
            }
            
            # Create document hash
            doc_id = hashlib.md5(f"{url}{title}".encode()).hexdigest()
            content_hash = hashlib.md5(f"{doc_id}{content}".encode()).hexdigest()
            
            return Document(
                id=f"fek_{doc_id}",
                title=title,
                url=url,
                source='fek',
                content=content,
                metadata=metadata,
                scraped_at=datetime.now().isoformat(),
                last_updated=datetime.now().isoformat(),
                hash=content_hash,
                language='el',
                document_type='legal_regulation'
            )
        
        except Exception as e:
            self.logger.error(f"Error processing FEK web document: {e}")
            return None
    
    async def scrape_eur_lex_documents(self, keyword: str, max_docs: int) -> List[Document]:
        """Scrape EU directives from EUR-Lex"""
        documents = []
        
        try:
            search_url = "https://eur-lex.europa.eu/search.html"
            params = {
                'qid': int(time.time()),
                'type': 'advanced',
                'lang': 'en',
                'text': keyword,
                'scope': 'EURLEX',
                'sort': 'date',
                'order': 'desc'
            }
            
            async with self.session.get(search_url, params=params) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    # Find document links
                    doc_links = soup.find_all('a', href=True)
                    
                    for link in doc_links[:max_docs]:
                        href = link.get('href', '')
                        text = link.get_text(strip=True)
                        
                        if any(term in text.lower() for term in ['directive', 'regulation', 'decision']):
                            doc = await self._process_eur_lex_document(href, text, keyword)
                            if doc and doc.id not in self.processed_documents:
                                documents.append(doc)
                                self.processed_documents.add(doc.id)
        
        except Exception as e:
            self.logger.error(f"Error scraping EUR-Lex for '{keyword}': {e}")
        
        return documents
    
    async def _process_eur_lex_document(self, url: str, title: str, keyword: str) -> Optional[Document]:
        """Process a single EUR-Lex document"""
        try:
            if not url.startswith('http'):
                url = f"https://eur-lex.europa.eu{url}"
            
            content = await self._download_document_content(url)
            
            # Extract metadata
            metadata = {
                'keyword': keyword,
                'content_length': len(content),
                'document_type': self._classify_eur_lex_document(title)
            }
            
            doc_id = hashlib.md5(url.encode()).hexdigest()
            content_hash = hashlib.md5(f"{doc_id}{content}".encode()).hexdigest()
            
            return Document(
                id=f"eur_lex_{doc_id}",
                title=title,
                url=url,
                source='eur_lex',
                content=content,
                metadata=metadata,
                scraped_at=datetime.now().isoformat(),
                last_updated=datetime.now().isoformat(),
                hash=content_hash,
                language='en',
                document_type='eu_directive'
            )
        
        except Exception as e:
            self.logger.error(f"Error processing EUR-Lex document: {e}")
            return None
    
    async def scrape_ministry_documents(self, ministry: str, keyword: str, max_docs: int) -> List[Document]:
        """Scrape ministry documents"""
        documents = []
        
        try:
            config = self.sources[ministry]
            base_url = config['base_url']
            
            # Search the ministry website
            search_url = f"{base_url}/search"
            params = {'q': keyword, 'type': 'all'}
            
            async with self.session.get(search_url, params=params) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    # Find relevant links
                    links = soup.find_all('a', href=True)
                    
                    for link in links[:max_docs]:
                        href = link.get('href', '')
                        text = link.get_text(strip=True)
                        
                        if any(safety_word in text.lower() for safety_word in 
                               ['πρώτες βοήθειες', 'ασφάλεια', 'εξοπλισμός', 'υγεία']):
                            
                            if not href.startswith('http'):
                                href = urljoin(base_url, href)
                            
                            doc = await self._process_ministry_document(href, text, keyword, ministry)
                            if doc and doc.id not in self.processed_documents:
                                documents.append(doc)
                                self.processed_documents.add(doc.id)
        
        except Exception as e:
            self.logger.error(f"Error scraping {ministry} for '{keyword}': {e}")
        
        return documents
    
    async def _process_ministry_document(self, url: str, title: str, keyword: str, ministry: str) -> Optional[Document]:
        """Process a single ministry document"""
        try:
            content = await self._download_document_content(url)
            
            metadata = {
                'keyword': keyword,
                'ministry': ministry,
                'content_length': len(content)
            }
            
            doc_id = hashlib.md5(url.encode()).hexdigest()
            content_hash = hashlib.md5(f"{doc_id}{content}".encode()).hexdigest()
            
            return Document(
                id=f"{ministry}_{doc_id}",
                title=title,
                url=url,
                source=ministry,
                content=content,
                metadata=metadata,
                scraped_at=datetime.now().isoformat(),
                last_updated=datetime.now().isoformat(),
                hash=content_hash,
                language='el',
                document_type='ministry_guidance'
            )
        
        except Exception as e:
            self.logger.error(f"Error processing ministry document: {e}")
            return None
    
    async def scrape_generic_documents(self, source: str, keyword: str, max_docs: int) -> List[Document]:
        """Generic document scraper for other sources"""
        documents = []
        
        try:
            config = self.sources[source]
            base_url = config['base_url']
            
            # Simple search implementation
            search_url = f"{base_url}/search"
            params = {'q': keyword}
            
            async with self.session.get(search_url, params=params) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    links = soup.find_all('a', href=True)
                    
                    for link in links[:max_docs]:
                        href = link.get('href', '')
                        text = link.get_text(strip=True)
                        
                        if keyword.lower() in text.lower():
                            if not href.startswith('http'):
                                href = urljoin(base_url, href)
                            
                            content = await self._download_document_content(href)
                            
                            doc_id = hashlib.md5(href.encode()).hexdigest()
                            content_hash = hashlib.md5(f"{doc_id}{content}".encode()).hexdigest()
                            
                            doc = Document(
                                id=f"{source}_{doc_id}",
                                title=text,
                                url=href,
                                source=source,
                                content=content,
                                metadata={'keyword': keyword, 'content_length': len(content)},
                                scraped_at=datetime.now().isoformat(),
                                last_updated=datetime.now().isoformat(),
                                hash=content_hash,
                                language='el',
                                document_type='generic'
                            )
                            
                            if doc.id not in self.processed_documents:
                                documents.append(doc)
                                self.processed_documents.add(doc.id)
        
        except Exception as e:
            self.logger.error(f"Error scraping {source} for '{keyword}': {e}")
        
        return documents
    
    async def _download_document_content(self, url: str) -> str:
        """Download and extract content from a document URL"""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    content_type = response.headers.get('content-type', '').lower()
                    
                    if 'pdf' in content_type:
                        # For PDFs, we'll extract text using a simple approach
                        # In production, you'd use PyPDF2 or pdfplumber
                        return f"PDF document: {url} (Content extraction needed)"
                    else:
                        # HTML content
                        html_content = await response.text()
                        return self._extract_text_from_html(html_content)
                else:
                    return f"Download failed: HTTP {response.status}"
        
        except Exception as e:
            return f"Download error: {e}"
    
    def _extract_text_from_html(self, html_content: str) -> str:
        """Extract clean text from HTML"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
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
    
    def _extract_fek_number(self, title: str) -> Optional[str]:
        """Extract ΦΕΚ number from title"""
        patterns = [
            r'ΦΕΚ\s+(\d+/\d+/\d+)',
            r'Φ\.Ε\.Κ\.\s+(\d+/\d+/\d+)',
            r'(\d+/\d+/\d+)\s*ΦΕΚ'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _classify_eur_lex_document(self, title: str) -> str:
        """Classify EUR-Lex document type"""
        title_lower = title.lower()
        
        if 'directive' in title_lower:
            return 'directive'
        elif 'regulation' in title_lower:
            return 'regulation'
        elif 'decision' in title_lower:
            return 'decision'
        else:
            return 'other'
    
    def _remove_duplicates(self, documents: List[Document]) -> List[Document]:
        """Remove duplicate documents based on hash"""
        seen_hashes = set()
        unique_docs = []
        
        for doc in documents:
            if doc.hash not in seen_hashes:
                seen_hashes.add(doc.hash)
                unique_docs.append(doc)
        
        return unique_docs
    
    async def save_documents(self, documents: List[Document]):
        """Save documents to JSON files"""
        try:
            # Save individual source files
            sources = {}
            for doc in documents:
                source = doc.source
                if source not in sources:
                    sources[source] = []
                sources[source].append(doc.to_dict())
            
            for source, docs in sources.items():
                filename = f"{source}_documents_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                file_path = self.data_dir / filename
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(docs, f, ensure_ascii=False, indent=2)
                
                self.logger.info(f"💾 Saved {len(docs)} {source} documents to {file_path}")
            
            # Save combined file
            all_docs = [doc.to_dict() for doc in documents]
            combined_file = self.data_dir / f"all_documents_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(combined_file, 'w', encoding='utf-8') as f:
                json.dump(all_docs, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"💾 Saved {len(all_docs)} total documents to {combined_file}")
            
        except Exception as e:
            self.logger.error(f"Error saving documents: {e}")
    
    async def update_documents(self) -> List[Document]:
        """Update existing documents and find new ones"""
        self.logger.info("🔄 Checking for document updates...")
        
        # Load existing documents
        existing_docs = []
        for file_path in self.data_dir.glob("*_documents_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    docs = json.load(f)
                    existing_docs.extend(docs)
            except Exception as e:
                self.logger.error(f"Error loading {file_path}: {e}")
        
        # Check for updates
        updated_docs = []
        for doc_data in existing_docs:
            try:
                # Check if document has been updated
                # This would involve checking the source URL for changes
                # For now, we'll re-scrape everything
                pass
            except Exception as e:
                self.logger.error(f"Error checking document updates: {e}")
        
        # Scrape new documents
        new_docs = await self.scrape_all_sources()
        
        return new_docs

async def main():
    """Main function to run the production scraper"""
    print("🚀 SafePack AI Production Scraper")
    print("=" * 50)
    
    async with ProductionScraper() as scraper:
        # Run comprehensive scraping
        documents = await scraper.scrape_all_sources(max_docs_per_source=15)
        
        # Print summary
        print("\n" + "=" * 50)
        print("📊 SCRAPING SUMMARY")
        print("=" * 50)
        
        sources = {}
        for doc in documents:
            source = doc.source
            if source not in sources:
                sources[source] = 0
            sources[source] += 1
        
        for source, count in sources.items():
            print(f"📄 {source.upper()}: {count} documents")
        
        print(f"✅ Total documents: {len(documents)}")
        print(f"💾 Saved to: {scraper.data_dir}")
        
        return documents

if __name__ == "__main__":
    # Run the production scraper
    documents = asyncio.run(main())
