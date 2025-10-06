#!/usr/bin/env python3
"""
SafePack AI Scraper Scheduler
Automated scheduling and monitoring for document scraping
"""

import asyncio
import schedule
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
import json
from production_scraper import ProductionScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)

class ScraperScheduler:
    """Scheduler for automated document scraping"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.data_dir = Path("data/scraped")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Schedule configuration
        self.schedules = {
            'daily': {
                'time': '06:00',
                'sources': ['fek', 'eur_lex'],
                'max_docs': 10
            },
            'weekly': {
                'time': 'sunday 08:00',
                'sources': ['ministry_health', 'ministry_labor', 'efka'],
                'max_docs': 20
            },
            'monthly': {
                'time': '1 09:00',
                'sources': ['fek', 'eur_lex', 'ministry_health', 'ministry_labor', 'efka'],
                'max_docs': 50
            }
        }
    
    def setup_schedules(self):
        """Set up automated schedules"""
        self.logger.info("📅 Setting up scraper schedules...")
        
        # Daily scraping for critical sources
        schedule.every().day.at(self.schedules['daily']['time']).do(
            self.run_scheduled_scraping, 
            'daily',
            self.schedules['daily']['sources'],
            self.schedules['daily']['max_docs']
        )
        
        # Weekly scraping for ministry sources
        schedule.every().sunday.at("08:00").do(
            self.run_scheduled_scraping,
            'weekly',
            self.schedules['weekly']['sources'],
            self.schedules['weekly']['max_docs']
        )
        
        # Monthly comprehensive scraping
        schedule.every().month.do(
            self.run_scheduled_scraping,
            'monthly',
            self.schedules['monthly']['sources'],
            self.schedules['monthly']['max_docs']
        )
        
        self.logger.info("✅ Schedules configured:")
        self.logger.info(f"   📅 Daily: {self.schedules['daily']['time']} - {self.schedules['daily']['sources']}")
        self.logger.info(f"   📅 Weekly: {self.schedules['weekly']['time']} - {self.schedules['weekly']['sources']}")
        self.logger.info(f"   📅 Monthly: {self.schedules['monthly']['time']} - {self.schedules['monthly']['sources']}")
    
    async def run_scheduled_scraping(self, schedule_type: str, sources: list, max_docs: int):
        """Run scheduled scraping"""
        self.logger.info(f"🔄 Running {schedule_type} scraping...")
        
        try:
            async with ProductionScraper() as scraper:
                # Filter sources for this run
                original_sources = scraper.sources.copy()
                scraper.sources = {k: v for k, v in original_sources.items() if k in sources}
                
                # Run scraping
                documents = await scraper.scrape_all_sources(max_docs_per_source=max_docs)
                
                # Log results
                self.logger.info(f"✅ {schedule_type} scraping complete: {len(documents)} documents")
                
                # Save schedule metadata
                self.save_schedule_metadata(schedule_type, len(documents), sources)
                
                return documents
        
        except Exception as e:
            self.logger.error(f"❌ Error in {schedule_type} scraping: {e}")
            return []
    
    def save_schedule_metadata(self, schedule_type: str, doc_count: int, sources: list):
        """Save metadata about scheduled runs"""
        metadata = {
            'schedule_type': schedule_type,
            'timestamp': datetime.now().isoformat(),
            'document_count': doc_count,
            'sources': sources,
            'status': 'success'
        }
        
        metadata_file = self.data_dir / f"schedule_metadata_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving schedule metadata: {e}")
    
    def run_scheduler(self):
        """Run the scheduler continuously"""
        self.logger.info("🚀 Starting SafePack AI Scraper Scheduler")
        self.logger.info("Press Ctrl+C to stop")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            self.logger.info("🛑 Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"❌ Scheduler error: {e}")
    
    async def run_immediate_scraping(self, sources: list = None, max_docs: int = 20):
        """Run immediate scraping (for testing)"""
        if sources is None:
            sources = ['fek', 'eur_lex', 'ministry_health']
        
        self.logger.info(f"🔄 Running immediate scraping for: {sources}")
        
        try:
            async with ProductionScraper() as scraper:
                # Filter sources
                original_sources = scraper.sources.copy()
                scraper.sources = {k: v for k, v in original_sources.items() if k in sources}
                
                documents = await scraper.scrape_all_sources(max_docs_per_source=max_docs)
                
                self.logger.info(f"✅ Immediate scraping complete: {len(documents)} documents")
                return documents
        
        except Exception as e:
            self.logger.error(f"❌ Error in immediate scraping: {e}")
            return []

def main():
    """Main function"""
    scheduler = ScraperScheduler()
    
    # Set up schedules
    scheduler.setup_schedules()
    
    # Run immediate test scraping
    print("🧪 Running immediate test scraping...")
    test_docs = asyncio.run(scheduler.run_immediate_scraping(['fek'], 5))
    print(f"✅ Test scraping complete: {len(test_docs)} documents")
    
    # Start the scheduler
    scheduler.run_scheduler()

if __name__ == "__main__":
    main()
