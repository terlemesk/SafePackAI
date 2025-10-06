#!/usr/bin/env python3
"""
Complete System Test for SafePack AI
Tests scraper, document processing, and chatbot integration
"""

import asyncio
import json
import time
import requests
from pathlib import Path
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CompleteSystemTest:
    """Test the complete SafePack AI system"""
    
    def __init__(self):
        self.data_dir = Path("data/scraped")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.api_base_url = "http://localhost:8000"
        
    async def test_scraper(self):
        """Test the scraper to get real documents"""
        logger.info("🔍 Testing Scraper...")
        
        try:
            # Run the simple test scraper
            from test_scraper_simple import SimpleTestScraper
            
            async with SimpleTestScraper() as scraper:
                documents = await scraper.scrape_sample_documents()
                file_path = await scraper.save_documents(documents)
                
                logger.info(f"✅ Scraper test passed: {len(documents)} documents")
                return documents, file_path
        
        except Exception as e:
            logger.error(f"❌ Scraper test failed: {e}")
            return None, None
    
    def test_document_processing(self, documents):
        """Test document processing"""
        logger.info("🔄 Testing Document Processing...")
        
        try:
            from document_processor import DocumentProcessor
            
            processor = DocumentProcessor()
            
            # Convert documents to dict format
            doc_dicts = [doc for doc in documents]
            
            # Process documents
            chunks = processor.process_document_batch(doc_dicts)
            
            logger.info(f"✅ Document processing test passed: {len(chunks)} chunks")
            return chunks
        
        except Exception as e:
            logger.error(f"❌ Document processing test failed: {e}")
            return None
    
    def test_api_server(self):
        """Test if API server is running"""
        logger.info("🌐 Testing API Server...")
        
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=10)
            
            if response.status_code == 200:
                logger.info("✅ API server is running")
                return True
            else:
                logger.error(f"❌ API server returned status {response.status_code}")
                return False
        
        except requests.exceptions.ConnectionError:
            logger.error("❌ API server is not running. Start it with: python -m src.api.main")
            return False
        except Exception as e:
            logger.error(f"❌ API server test failed: {e}")
            return False
    
    def test_chatbot_api(self):
        """Test chatbot API endpoints"""
        logger.info("🤖 Testing Chatbot API...")
        
        try:
            # Test chat endpoint
            chat_request = {
                "message": "I run a hotel with 25 rooms and a pool. What safety equipment do I need?",
                "user_id": "test_user",
                "session_id": f"test_session_{int(time.time())}",
                "include_cost_analysis": True,
                "language": "el"
            }
            
            response = requests.post(
                f"{self.api_base_url}/api/chat/",
                json=chat_request,
                headers={"Authorization": "Bearer dev-key-123"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info("✅ Chatbot API test passed")
                logger.info(f"   Response: {data['response'][:100]}...")
                logger.info(f"   Processing time: {data['processing_time']:.2f}s")
                return data
            else:
                logger.error(f"❌ Chatbot API returned status {response.status_code}")
                logger.error(f"   Response: {response.text}")
                return None
        
        except Exception as e:
            logger.error(f"❌ Chatbot API test failed: {e}")
            return None
    
    def test_scraper_api(self):
        """Test scraper API endpoints"""
        logger.info("📄 Testing Scraper API...")
        
        try:
            # Test scraper trigger
            scraper_request = {
                "sources": ["fek"],
                "max_docs_per_source": 2,
                "keywords": ["πρώτες βοήθειες"],
                "force_update": True
            }
            
            response = requests.post(
                f"{self.api_base_url}/api/scraper/trigger",
                json=scraper_request,
                headers={"Authorization": "Bearer dev-key-123"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info("✅ Scraper API test passed")
                logger.info(f"   Job ID: {data['job_id']}")
                logger.info(f"   Documents found: {data['documents_found']}")
                return data
            else:
                logger.error(f"❌ Scraper API returned status {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"❌ Scraper API test failed: {e}")
            return None
    
    def test_rag_api(self):
        """Test RAG API endpoints"""
        logger.info("🔍 Testing RAG API...")
        
        try:
            # Test RAG search
            rag_request = {
                "query": "What safety equipment is required for hotels?",
                "max_results": 3,
                "similarity_threshold": 0.7,
                "include_metadata": True
            }
            
            response = requests.post(
                f"{self.api_base_url}/api/rag/search",
                json=rag_request,
                headers={"Authorization": "Bearer dev-key-123"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info("✅ RAG API test passed")
                logger.info(f"   Results found: {data['total_results']}")
                logger.info(f"   Processing time: {data['processing_time']:.2f}s")
                return data
            else:
                logger.error(f"❌ RAG API returned status {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"❌ RAG API test failed: {e}")
            return None
    
    def test_complete_workflow(self):
        """Test complete workflow from scraper to chatbot"""
        logger.info("🔄 Testing Complete Workflow...")
        
        try:
            # 1. Test scraper
            documents, file_path = asyncio.run(self.test_scraper())
            if not documents:
                return False
            
            # 2. Test document processing
            chunks = self.test_document_processing(documents)
            if not chunks:
                return False
            
            # 3. Test API server
            if not self.test_api_server():
                return False
            
            # 4. Test chatbot with real data
            chat_result = self.test_chatbot_api()
            if not chat_result:
                return False
            
            # 5. Test scraper API
            scraper_result = self.test_scraper_api()
            if not scraper_result:
                return False
            
            # 6. Test RAG API
            rag_result = self.test_rag_api()
            if not rag_result:
                return False
            
            logger.info("✅ Complete workflow test passed!")
            return True
        
        except Exception as e:
            logger.error(f"❌ Complete workflow test failed: {e}")
            return False
    
    def run_comprehensive_test(self):
        """Run comprehensive test suite"""
        print("🧪 SafePack AI - Complete System Test")
        print("=" * 60)
        
        test_results = {
            'scraper': False,
            'document_processing': False,
            'api_server': False,
            'chatbot_api': False,
            'scraper_api': False,
            'rag_api': False,
            'complete_workflow': False
        }
        
        # Test 1: Scraper
        try:
            documents, file_path = asyncio.run(self.test_scraper())
            test_results['scraper'] = documents is not None
        except Exception as e:
            logger.error(f"Scraper test failed: {e}")
        
        # Test 2: Document Processing
        if test_results['scraper']:
            try:
                chunks = self.test_document_processing(documents)
                test_results['document_processing'] = chunks is not None
            except Exception as e:
                logger.error(f"Document processing test failed: {e}")
        
        # Test 3: API Server
        try:
            test_results['api_server'] = self.test_api_server()
        except Exception as e:
            logger.error(f"API server test failed: {e}")
        
        # Test 4: Chatbot API
        if test_results['api_server']:
            try:
                chat_result = self.test_chatbot_api()
                test_results['chatbot_api'] = chat_result is not None
            except Exception as e:
                logger.error(f"Chatbot API test failed: {e}")
        
        # Test 5: Scraper API
        if test_results['api_server']:
            try:
                scraper_result = self.test_scraper_api()
                test_results['scraper_api'] = scraper_result is not None
            except Exception as e:
                logger.error(f"Scraper API test failed: {e}")
        
        # Test 6: RAG API
        if test_results['api_server']:
            try:
                rag_result = self.test_rag_api()
                test_results['rag_api'] = rag_result is not None
            except Exception as e:
                logger.error(f"RAG API test failed: {e}")
        
        # Test 7: Complete Workflow
        try:
            test_results['complete_workflow'] = self.test_complete_workflow()
        except Exception as e:
            logger.error(f"Complete workflow test failed: {e}")
        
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
            print("🎉 All tests passed! System is ready for production.")
        elif passed_tests >= total_tests * 0.8:
            print("⚠️ Most tests passed. Minor issues to fix.")
        else:
            print("❌ Multiple test failures. System needs significant work.")
        
        return test_results

def main():
    """Main test function"""
    tester = CompleteSystemTest()
    results = tester.run_comprehensive_test()
    return results

if __name__ == "__main__":
    results = main()
