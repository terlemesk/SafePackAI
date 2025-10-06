#!/usr/bin/env python3
"""
Test script for SafePack AI Production Scraper
Comprehensive testing of the scraper system
"""

import asyncio
import json
from pathlib import Path
from production_scraper import ProductionScraper
from document_processor import DocumentProcessor
from scraper_scheduler import ScraperScheduler
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScraperTester:
    """Test the production scraper system"""
    
    def __init__(self):
        self.data_dir = Path("data/scraped")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    async def test_basic_scraping(self):
        """Test basic scraping functionality"""
        print("🧪 Testing Basic Scraping")
        print("-" * 40)
        
        try:
            async with ProductionScraper() as scraper:
                # Test FEK scraping
                print("📄 Testing FEK scraping...")
                fek_docs = await scraper.scrape_fek_documents(['πρώτες βοήθειες'], 3)
                print(f"✅ FEK documents: {len(fek_docs)}")
                
                # Test EUR-Lex scraping
                print("🇪🇺 Testing EUR-Lex scraping...")
                eu_docs = await scraper.scrape_eur_lex_documents(['workplace safety'], 2)
                print(f"✅ EUR-Lex documents: {len(eu_docs)}")
                
                # Test Ministry scraping
                print("🏛️ Testing Ministry scraping...")
                ministry_docs = await scraper.scrape_ministry_documents('ministry_health', 'ασφάλεια', 2)
                print(f"✅ Ministry documents: {len(ministry_docs)}")
                
                return fek_docs + eu_docs + ministry_docs
        
        except Exception as e:
            print(f"❌ Basic scraping test failed: {e}")
            return []
    
    async def test_full_scraping(self):
        """Test full scraping system"""
        print("\n🚀 Testing Full Scraping System")
        print("-" * 40)
        
        try:
            async with ProductionScraper() as scraper:
                # Run comprehensive scraping
                documents = await scraper.scrape_all_sources(max_docs_per_source=5)
                
                print(f"✅ Total documents scraped: {len(documents)}")
                
                # Analyze results
                sources = {}
                for doc in documents:
                    source = doc.source
                    if source not in sources:
                        sources[source] = 0
                    sources[source] += 1
                
                print("📊 Document sources:")
                for source, count in sources.items():
                    print(f"   • {source}: {count} documents")
                
                return documents
        
        except Exception as e:
            print(f"❌ Full scraping test failed: {e}")
            return []
    
    def test_document_processing(self, documents):
        """Test document processing"""
        print("\n🔄 Testing Document Processing")
        print("-" * 40)
        
        try:
            processor = DocumentProcessor()
            
            # Convert documents to dict format
            doc_dicts = [doc.to_dict() for doc in documents]
            
            # Process documents
            chunks = processor.process_document_batch(doc_dicts)
            
            print(f"✅ Processed {len(chunks)} chunks from {len(documents)} documents")
            
            # Get statistics
            stats = processor.get_document_statistics(chunks)
            
            print("📊 Processing statistics:")
            print(f"   • Total chunks: {stats['total_chunks']}")
            print(f"   • Average chunk size: {stats['average_chunk_size']:.0f} characters")
            print(f"   • Legal metadata found: {stats['legal_metadata_found']} chunks")
            
            return chunks
        
        except Exception as e:
            print(f"❌ Document processing test failed: {e}")
            return []
    
    def test_scheduler(self):
        """Test scheduler functionality"""
        print("\n📅 Testing Scheduler")
        print("-" * 40)
        
        try:
            scheduler = ScraperScheduler()
            
            # Test immediate scraping
            print("🧪 Testing immediate scraping...")
            test_docs = asyncio.run(scheduler.run_immediate_scraping(['fek'], 2))
            print(f"✅ Immediate scraping: {len(test_docs)} documents")
            
            # Test schedule setup
            print("📅 Testing schedule setup...")
            scheduler.setup_schedules()
            print("✅ Schedules configured")
            
            return True
        
        except Exception as e:
            print(f"❌ Scheduler test failed: {e}")
            return False
    
    def test_data_quality(self, documents):
        """Test data quality"""
        print("\n🔍 Testing Data Quality")
        print("-" * 40)
        
        quality_issues = []
        
        for doc in documents:
            # Check required fields
            if not doc.title:
                quality_issues.append(f"Missing title: {doc.id}")
            
            if not doc.content:
                quality_issues.append(f"Missing content: {doc.id}")
            
            if len(doc.content) < 100:
                quality_issues.append(f"Short content: {doc.id} ({len(doc.content)} chars)")
            
            # Check for Greek text
            if doc.language == 'el' and not any(ord(char) > 127 for char in doc.content):
                quality_issues.append(f"Possible non-Greek content: {doc.id}")
        
        if quality_issues:
            print(f"⚠️ Found {len(quality_issues)} quality issues:")
            for issue in quality_issues[:5]:  # Show first 5
                print(f"   • {issue}")
            if len(quality_issues) > 5:
                print(f"   ... and {len(quality_issues) - 5} more")
        else:
            print("✅ No quality issues found")
        
        return len(quality_issues) == 0
    
    def test_file_operations(self):
        """Test file operations"""
        print("\n💾 Testing File Operations")
        print("-" * 40)
        
        try:
            # Check data directory
            if not self.data_dir.exists():
                self.data_dir.mkdir(parents=True, exist_ok=True)
                print("✅ Created data directory")
            
            # Check for existing files
            json_files = list(self.data_dir.glob("*.json"))
            print(f"📄 Found {len(json_files)} JSON files in data directory")
            
            # Test file reading
            for file_path in json_files[:3]:  # Test first 3 files
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    print(f"✅ Successfully read {file_path.name}")
                except Exception as e:
                    print(f"❌ Error reading {file_path.name}: {e}")
            
            return True
        
        except Exception as e:
            print(f"❌ File operations test failed: {e}")
            return False
    
    async def run_comprehensive_test(self):
        """Run comprehensive test suite"""
        print("🧪 SafePack AI Production Scraper - Comprehensive Test")
        print("=" * 60)
        
        test_results = {
            'basic_scraping': False,
            'full_scraping': False,
            'document_processing': False,
            'scheduler': False,
            'data_quality': False,
            'file_operations': False
        }
        
        # Test 1: Basic scraping
        try:
            documents = await self.test_basic_scraping()
            test_results['basic_scraping'] = len(documents) > 0
        except Exception as e:
            print(f"❌ Basic scraping test failed: {e}")
        
        # Test 2: Full scraping
        try:
            documents = await self.test_full_scraping()
            test_results['full_scraping'] = len(documents) > 0
        except Exception as e:
            print(f"❌ Full scraping test failed: {e}")
        
        # Test 3: Document processing
        if documents:
            try:
                chunks = self.test_document_processing(documents)
                test_results['document_processing'] = len(chunks) > 0
            except Exception as e:
                print(f"❌ Document processing test failed: {e}")
        
        # Test 4: Scheduler
        try:
            scheduler_ok = self.test_scheduler()
            test_results['scheduler'] = scheduler_ok
        except Exception as e:
            print(f"❌ Scheduler test failed: {e}")
        
        # Test 5: Data quality
        if documents:
            try:
                quality_ok = self.test_data_quality(documents)
                test_results['data_quality'] = quality_ok
            except Exception as e:
                print(f"❌ Data quality test failed: {e}")
        
        # Test 6: File operations
        try:
            file_ok = self.test_file_operations()
            test_results['file_operations'] = file_ok
        except Exception as e:
            print(f"❌ File operations test failed: {e}")
        
        # Print results
        print("\n📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        passed_tests = 0
        total_tests = len(test_results)
        
        for test_name, result in test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name.replace('_', ' ').title()}: {status}")
            if result:
                passed_tests += 1
        
        print(f"\n🎯 Overall: {passed_tests}/{total_tests} tests passed")
        
        if passed_tests == total_tests:
            print("🎉 All tests passed! Scraper is ready for production.")
        elif passed_tests >= total_tests * 0.8:
            print("⚠️ Most tests passed. Minor issues to fix.")
        else:
            print("❌ Multiple test failures. Scraper needs significant work.")
        
        return test_results

async def main():
    """Main test function"""
    tester = ScraperTester()
    results = await tester.run_comprehensive_test()
    return results

if __name__ == "__main__":
    results = asyncio.run(main())
