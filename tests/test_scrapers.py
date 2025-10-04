"""
Test cases for web scrapers
"""

import pytest
import asyncio
from src.scrapers import FEKScraper, EULexScraper, MinistryScraper


class TestFEKScraper:
    """Test cases for FEK scraper"""
    
    def test_fek_scraper_initialization(self):
        """Test FEK scraper initialization"""
        scraper = FEKScraper()
        assert scraper.get_source_name() == "fek"
        assert scraper.base_url == "https://www.et.gr"
    
    def test_fek_number_extraction(self):
        """Test ΦΕΚ number extraction"""
        scraper = FEKScraper()
        
        # Test title extraction
        title = "ΦΕΚ Β' 3112/2023 - ΚΑΝΟΝΙΣΜΟΣ ΑΣΦΑΛΕΙΑΣ ΞΕΝΟΔΟΧΕΙΩΝ"
        fek_number = scraper._extract_fek_number(title, "")
        assert fek_number == "3112/2023"
        
        # Test content extraction
        content = "Ο παρών κανονισμός ΦΕΚ 1234/2022 ισχύει από..."
        fek_number = scraper._extract_fek_number("", content)
        assert fek_number == "1234/2022"
    
    def test_duplicate_removal(self):
        """Test duplicate document removal"""
        scraper = FEKScraper()
        
        documents = [
            {"document_id": "1", "title": "Document 1"},
            {"document_id": "2", "title": "Document 2"},
            {"document_id": "1", "title": "Document 1 Duplicate"},
            {"document_id": "3", "title": "Document 3"}
        ]
        
        unique_docs = scraper._remove_duplicates(documents)
        assert len(unique_docs) == 3
        assert unique_docs[0]["document_id"] == "1"
        assert unique_docs[1]["document_id"] == "2"
        assert unique_docs[2]["document_id"] == "3"


class TestEULexScraper:
    """Test cases for EUR-Lex scraper"""
    
    def test_eu_lex_scraper_initialization(self):
        """Test EUR-Lex scraper initialization"""
        scraper = EULexScraper()
        assert scraper.get_source_name() == "eu_lex"
        assert scraper.base_url == "https://eur-lex.europa.eu"
    
    def test_celex_number_extraction(self):
        """Test CELEX number extraction"""
        scraper = EULexScraper()
        
        # Test URL extraction
        url = "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32019L0001"
        celex = scraper._extract_celex_number(url, "")
        assert celex == "32019L0001"
        
        # Test content extraction
        content = "Directive 89/391/EEC (CELEX: 31989L0391)"
        celex = scraper._extract_celex_number("", content)
        assert celex == "31989L0391"
    
    def test_directive_number_extraction(self):
        """Test directive number extraction"""
        scraper = EULexScraper()
        
        content = "Council Directive 89/391/EEC of 12 June 1989"
        directive = scraper._extract_directive_number(content)
        assert directive == "89/391/EEC"
        
        content = "Directive 2003/88/EC"
        directive = scraper._extract_directive_number(content)
        assert directive == "2003/88/EC"
    
    def test_duplicate_removal(self):
        """Test duplicate document removal"""
        scraper = EULexScraper()
        
        documents = [
            {"celex_number": "32019L0001", "title": "Directive 1"},
            {"celex_number": "32019L0002", "title": "Directive 2"},
            {"celex_number": "32019L0001", "title": "Directive 1 Duplicate"},
            {"url": "https://example.com/doc3", "title": "Document 3"}
        ]
        
        unique_docs = scraper._remove_duplicates(documents)
        assert len(unique_docs) == 3


class TestMinistryScraper:
    """Test cases for Ministry scraper"""
    
    def test_ministry_scraper_initialization(self):
        """Test Ministry scraper initialization"""
        scraper = MinistryScraper()
        assert scraper.get_source_name() == "ministry"
        assert "health" in scraper.ministry_urls
        assert "labor" in scraper.ministry_urls
    
    def test_document_number_extraction(self):
        """Test document number extraction"""
        scraper = MinistryScraper()
        
        content = "Αριθμός Πρωτοκόλλου: 12345/2023"
        doc_number = scraper._extract_document_number(content)
        assert doc_number == "12345"
        
        content = "Α.Π. 67890"
        doc_number = scraper._extract_document_number(content)
        assert doc_number == "67890"
    
    def test_duplicate_removal(self):
        """Test duplicate document removal"""
        scraper = MinistryScraper()
        
        documents = [
            {"url": "https://example.com/doc1", "title": "Document 1"},
            {"url": "https://example.com/doc2", "title": "Document 2"},
            {"url": "https://example.com/doc1", "title": "Document 1 Duplicate"},
            {"url": "https://example.com/doc3", "title": "Document 3"}
        ]
        
        unique_docs = scraper._remove_duplicates(documents)
        assert len(unique_docs) == 3


class TestBaseScraper:
    """Test cases for base scraper functionality"""
    
    def test_metadata_extraction(self):
        """Test metadata extraction from content"""
        from src.scrapers.base_scraper import BaseScraper
        
        scraper = BaseScraper()
        
        content = """
        ΦΕΚ Β' 3112/2023
        Αριθμός Πρωτοκόλλου: 12345/2023
        Ημερομηνία: 10/11/2023
        
        Ο παρών κανονισμός αφορά την ασφάλεια ξενοδοχείων.
        Απαιτείται εξοπλισμός πρώτων βοηθειών και πυροσβεστήρες.
        """
        
        metadata = scraper._extract_metadata(content, "https://example.com")
        
        assert "law_numbers" in metadata
        assert "12345" in metadata["law_numbers"]
        assert "dates" in metadata
        assert "10/11/2023" in metadata["dates"]
        assert "keywords" in metadata
        assert "πρώτες βοήθειες" in metadata["keywords"]
        assert "πυροσβεστήρες" in metadata["keywords"]
    
    def test_html_text_extraction(self):
        """Test HTML text extraction"""
        from src.scrapers.base_scraper import BaseScraper
        
        scraper = BaseScraper()
        
        html_content = """
        <html>
            <head><title>Test Document</title></head>
            <body>
                <h1>Main Title</h1>
                <p>This is a paragraph with <strong>important</strong> text.</p>
                <script>alert('This should be removed');</script>
            </body>
        </html>
        """
        
        text = scraper._extract_text_from_html(html_content)
        
        assert "Main Title" in text
        assert "important" in text
        assert "alert" not in text  # Script content should be removed
        assert "<" not in text  # HTML tags should be removed


if __name__ == "__main__":
    pytest.main([__file__])
