#!/usr/bin/env python3
"""
Perfect SafePack AI System Runner
Runs scraper, processes documents, starts API, and tests everything
"""

import asyncio
import subprocess
import time
import sys
import os
from pathlib import Path
import logging
import signal
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PerfectSystemRunner:
    """Runs the complete SafePack AI system perfectly"""
    
    def __init__(self):
        self.api_process = None
        self.data_dir = Path("data/scraped")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    def setup_environment(self):
        """Setup the environment"""
        logger.info("🔧 Setting up environment...")
        
        try:
            # Create .env file if it doesn't exist
            if not Path(".env").exists():
                env_content = """# SafePack AI Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true
SAFEPACK_API_KEY=dev-key-123
OPENAI_API_KEY=your-openai-api-key-here
"""
                with open(".env", "w") as f:
                    f.write(env_content)
                logger.info("✅ Created .env file")
            
            # Create logs directory
            Path("logs").mkdir(exist_ok=True)
            
            logger.info("✅ Environment setup complete")
            return True
        
        except Exception as e:
            logger.error(f"❌ Environment setup failed: {e}")
            return False
    
    async def run_scraper(self):
        """Run the scraper to get documents"""
        logger.info("📄 Running scraper to get documents...")
        
        try:
            # Run the simple test scraper
            from test_scraper_simple import SimpleTestScraper
            
            async with SimpleTestScraper() as scraper:
                documents = await scraper.scrape_sample_documents()
                file_path = await scraper.save_documents(documents)
                
                logger.info(f"✅ Scraper completed: {len(documents)} documents")
                logger.info(f"💾 Documents saved to: {file_path}")
                return documents
        
        except Exception as e:
            logger.error(f"❌ Scraper failed: {e}")
            return None
    
    def process_documents(self, documents):
        """Process documents for RAG"""
        logger.info("🔄 Processing documents for RAG...")
        
        try:
            from document_processor import DocumentProcessor
            
            processor = DocumentProcessor()
            
            # Process documents
            chunks = processor.process_document_batch(documents)
            
            logger.info(f"✅ Document processing completed: {len(chunks)} chunks")
            return chunks
        
        except Exception as e:
            logger.error(f"❌ Document processing failed: {e}")
            return None
    
    def start_api_server(self):
        """Start the API server"""
        logger.info("🚀 Starting API server...")
        
        try:
            # Start the API server in a subprocess
            self.api_process = subprocess.Popen([
                sys.executable, "-m", "src.api.main"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for server to start
            time.sleep(5)
            
            # Check if server is running
            import requests
            try:
                response = requests.get("http://localhost:8000/health", timeout=10)
                if response.status_code == 200:
                    logger.info("✅ API server started successfully")
                    return True
                else:
                    logger.error(f"❌ API server returned status {response.status_code}")
                    return False
            except requests.exceptions.ConnectionError:
                logger.error("❌ API server failed to start")
                return False
        
        except Exception as e:
            logger.error(f"❌ Failed to start API server: {e}")
            return False
    
    def test_system(self):
        """Test the complete system"""
        logger.info("🧪 Testing complete system...")
        
        try:
            from test_complete_system import CompleteSystemTest
            
            tester = CompleteSystemTest()
            results = tester.run_comprehensive_test()
            
            # Check if all tests passed
            passed_tests = sum(1 for result in results.values() if result)
            total_tests = len(results)
            
            if passed_tests == total_tests:
                logger.info("🎉 All tests passed! System is perfect!")
                return True
            else:
                logger.warning(f"⚠️ {passed_tests}/{total_tests} tests passed")
                return False
        
        except Exception as e:
            logger.error(f"❌ System test failed: {e}")
            return False
    
    def run_demo_chat(self):
        """Run a demo chat session"""
        logger.info("💬 Running demo chat session...")
        
        try:
            import requests
            
            # Demo chat messages
            demo_messages = [
                "I run a hotel with 25 rooms and a pool. What safety equipment do I need?",
                "I manage an office building with 50 employees in Athens. What are the requirements?",
                "I'm going hiking to Mount Olympus this weekend. What should I bring?"
            ]
            
            for i, message in enumerate(demo_messages, 1):
                logger.info(f"📝 Demo message {i}: {message}")
                
                chat_request = {
                    "message": message,
                    "user_id": "demo_user",
                    "session_id": f"demo_session_{int(time.time())}",
                    "include_cost_analysis": True,
                    "language": "el"
                }
                
                response = requests.post(
                    "http://localhost:8000/api/chat/",
                    json=chat_request,
                    headers={"Authorization": "Bearer dev-key-123"},
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"✅ Response {i}: {data['response'][:100]}...")
                    logger.info(f"   Processing time: {data['processing_time']:.2f}s")
                else:
                    logger.error(f"❌ Chat {i} failed: {response.status_code}")
                
                time.sleep(2)  # Wait between messages
            
            logger.info("✅ Demo chat session completed")
            return True
        
        except Exception as e:
            logger.error(f"❌ Demo chat failed: {e}")
            return False
    
    def stop_api_server(self):
        """Stop the API server"""
        if self.api_process:
            logger.info("🛑 Stopping API server...")
            self.api_process.terminate()
            self.api_process.wait()
            logger.info("✅ API server stopped")
    
    def run_perfect_system(self):
        """Run the complete perfect system"""
        logger.info("🚀 SafePack AI - Perfect System Runner")
        logger.info("=" * 60)
        
        try:
            # Step 1: Setup environment
            if not self.setup_environment():
                return False
            
            # Step 2: Run scraper
            documents = asyncio.run(self.run_scraper())
            if not documents:
                logger.error("❌ Scraper failed, cannot continue")
                return False
            
            # Step 3: Process documents
            chunks = self.process_documents(documents)
            if not chunks:
                logger.error("❌ Document processing failed, cannot continue")
                return False
            
            # Step 4: Start API server
            if not self.start_api_server():
                logger.error("❌ API server failed to start")
                return False
            
            # Step 5: Test system
            if not self.test_system():
                logger.warning("⚠️ Some tests failed, but continuing...")
            
            # Step 6: Run demo chat
            if not self.run_demo_chat():
                logger.warning("⚠️ Demo chat failed, but system is running")
            
            logger.info("\n🎉 PERFECT SYSTEM IS RUNNING!")
            logger.info("=" * 60)
            logger.info("✅ Scraper: Documents collected")
            logger.info("✅ Processing: Documents processed for RAG")
            logger.info("✅ API Server: Running on http://localhost:8000")
            logger.info("✅ Chatbot: Ready for conversations")
            logger.info("✅ RAG System: Ready for document search")
            logger.info("")
            logger.info("🔗 API Documentation: http://localhost:8000/docs")
            logger.info("💬 Chat API: http://localhost:8000/api/chat/")
            logger.info("📄 Scraper API: http://localhost:8000/api/scraper/")
            logger.info("🔍 RAG API: http://localhost:8000/api/rag/")
            logger.info("")
            logger.info("Press Ctrl+C to stop the system")
            
            # Keep the system running
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("\n🛑 Stopping system...")
                self.stop_api_server()
                logger.info("✅ System stopped")
                return True
        
        except Exception as e:
            logger.error(f"❌ System failed: {e}")
            self.stop_api_server()
            return False

def main():
    """Main function"""
    runner = PerfectSystemRunner()
    
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        logger.info("\n🛑 Received interrupt signal...")
        runner.stop_api_server()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Run the perfect system
    success = runner.run_perfect_system()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
