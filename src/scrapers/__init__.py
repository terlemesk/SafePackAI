"""
Web scrapers for Greek legal documents and safety standards
"""

from .fek_scraper import FEKScraper
from .eu_lex_scraper import EULexScraper
from .ministry_scraper import MinistryScraper
from .base_scraper import BaseScraper

__all__ = ["FEKScraper", "EULexScraper", "MinistryScraper", "BaseScraper"]
