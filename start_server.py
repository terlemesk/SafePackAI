#!/usr/bin/env python3
"""
Startup script for SafePack AI server
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    """Start the SafePack AI server"""
    print("🚀 Starting SafePack AI Server...")
    print("📋 Built for FirstAidShop.gr")
    print("🧠 Regulation-Aware Safety Recommendation Chatbot")
    print("-" * 50)
    
    # Check for required environment variables
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  WARNING: OPENAI_API_KEY not found in environment variables")
        print("   Please set your OpenAI API key in the .env file or environment")
        print("   The server will start but API calls will fail without a valid key")
        print()
    
    # Start the server
    try:
        uvicorn.run(
            "src.api.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
