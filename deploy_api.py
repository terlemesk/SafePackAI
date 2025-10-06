#!/usr/bin/env python3
"""
SafePack AI API Deployment Script
Deploy the API service for FAS-Agents integration
"""

import os
import sys
import subprocess
import json
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_requirements():
    """Check if all requirements are met"""
    logger.info("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        logger.error("❌ Python 3.8+ required")
        return False
    
    # Check if virtual environment exists
    venv_path = Path("safepack_env")
    if not venv_path.exists():
        logger.error("❌ Virtual environment not found. Run: python3 -m venv safepack_env")
        return False
    
    # Check if requirements file exists
    req_file = Path("requirements_scraper.txt")
    if not req_file.exists():
        logger.error("❌ Requirements file not found")
        return False
    
    logger.info("✅ Requirements check passed")
    return True

def install_dependencies():
    """Install required dependencies"""
    logger.info("📦 Installing dependencies...")
    
    try:
        # Activate virtual environment and install
        if os.name == 'nt':  # Windows
            activate_cmd = "safepack_env\\Scripts\\activate"
            pip_cmd = "safepack_env\\Scripts\\pip"
        else:  # Unix/Linux/Mac
            activate_cmd = "source safepack_env/bin/activate"
            pip_cmd = "safepack_env/bin/pip"
        
        # Install requirements
        result = subprocess.run([
            pip_cmd, "install", "-r", "requirements_scraper.txt"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"❌ Failed to install dependencies: {result.stderr}")
            return False
        
        logger.info("✅ Dependencies installed successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error installing dependencies: {e}")
        return False

def create_env_file():
    """Create environment configuration file"""
    logger.info("⚙️ Creating environment configuration...")
    
    env_content = """# SafePack AI API Configuration
# Copy this to .env and update with your values

# API Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=false

# API Security
SAFEPACK_API_KEY=your-secure-api-key-here

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Database Configuration (for production)
DATABASE_URL=sqlite:///./safepack.db

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,https://your-fas-agents-domain.com

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/safepack.log

# Scraper Configuration
SCRAPER_ENABLED=true
SCRAPER_SCHEDULE=daily
SCRAPER_MAX_DOCS=20

# RAG Configuration
RAG_ENABLED=true
RAG_MODEL=sentence-transformers/all-MiniLM-L6-v2
RAG_CHUNK_SIZE=1000
RAG_CHUNK_OVERLAP=200
"""
    
    try:
        with open("env.example", "w") as f:
            f.write(env_content)
        
        logger.info("✅ Environment configuration created")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error creating environment file: {e}")
        return False

def create_startup_script():
    """Create startup script for the API"""
    logger.info("🚀 Creating startup script...")
    
    startup_content = """#!/bin/bash
# SafePack AI API Startup Script

echo "🚀 Starting SafePack AI API..."

# Check if virtual environment exists
if [ ! -d "safepack_env" ]; then
    echo "❌ Virtual environment not found. Creating..."
    python3 -m venv safepack_env
    source safepack_env/bin/activate
    pip install -r requirements_scraper.txt
else
    echo "✅ Virtual environment found"
fi

# Activate virtual environment
source safepack_env/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️ .env file not found. Copying from env.example..."
    cp env.example .env
    echo "📝 Please update .env with your configuration"
fi

# Create logs directory
mkdir -p logs

# Start the API
echo "🌐 Starting API server..."
python -m src.api.main
"""
    
    try:
        with open("start_api.sh", "w") as f:
            f.write(startup_content)
        
        # Make executable
        os.chmod("start_api.sh", 0o755)
        
        logger.info("✅ Startup script created")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error creating startup script: {e}")
        return False

def create_docker_config():
    """Create Docker configuration for deployment"""
    logger.info("🐳 Creating Docker configuration...")
    
    dockerfile_content = """FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    g++ \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements_scraper.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements_scraper.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8000/health || exit 1

# Start the application
CMD ["python", "-m", "src.api.main"]
"""
    
    docker_compose_content = """version: '3.8'

services:
  safepack-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - HOST=0.0.0.0
      - PORT=8000
      - DEBUG=false
      - SAFEPACK_API_KEY=${SAFEPACK_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
"""
    
    try:
        with open("Dockerfile", "w") as f:
            f.write(dockerfile_content)
        
        with open("docker-compose.yml", "w") as f:
            f.write(docker_compose_content)
        
        logger.info("✅ Docker configuration created")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error creating Docker configuration: {e}")
        return False

def create_deployment_guide():
    """Create deployment guide"""
    logger.info("📚 Creating deployment guide...")
    
    guide_content = """# SafePack AI API Deployment Guide

## 🚀 Quick Start

### 1. Local Development
```bash
# Install dependencies
pip install -r requirements_scraper.txt

# Configure environment
cp env.example .env
# Edit .env with your API keys

# Start the API
python -m src.api.main
```

### 2. Production Deployment

#### Option A: Direct Deployment
```bash
# Install dependencies
pip install -r requirements_scraper.txt

# Configure environment
cp env.example .env
# Update .env with production values

# Start with startup script
./start_api.sh
```

#### Option B: Docker Deployment
```bash
# Build Docker image
docker build -t safepack-api .

# Run with Docker Compose
docker-compose up -d
```

#### Option C: Cloud Deployment

##### Railway
1. Connect your GitHub repository
2. Set environment variables
3. Deploy automatically

##### Heroku
1. Create Heroku app
2. Set environment variables
3. Deploy with git push

##### AWS/GCP/Azure
1. Use container services
2. Set up load balancer
3. Configure auto-scaling

## 🔧 Configuration

### Environment Variables
- `HOST`: API host (default: 0.0.0.0)
- `PORT`: API port (default: 8000)
- `DEBUG`: Debug mode (default: false)
- `SAFEPACK_API_KEY`: API authentication key
- `OPENAI_API_KEY`: OpenAI API key
- `DATABASE_URL`: Database connection string
- `ALLOWED_ORIGINS`: CORS allowed origins

### API Endpoints
- `GET /health` - Health check
- `POST /api/chat/` - Chat endpoint
- `POST /api/scraper/trigger` - Trigger scraping
- `GET /api/rag/search` - Search documents

## 🔒 Security

### API Authentication
- Use strong API keys
- Implement rate limiting
- Enable HTTPS in production
- Configure CORS properly

### Environment Security
- Never commit .env files
- Use environment-specific configs
- Rotate API keys regularly
- Monitor access logs

## 📊 Monitoring

### Health Checks
- Endpoint: `/health`
- Response time monitoring
- Error rate tracking
- Resource usage monitoring

### Logging
- Application logs in `logs/`
- Error tracking
- Performance metrics
- User activity logs

## 🔄 Updates

### Code Updates
1. Pull latest changes
2. Install new dependencies
3. Restart service
4. Verify health check

### Database Updates
1. Backup existing data
2. Run migrations
3. Verify data integrity
4. Update indexes if needed

## 🆘 Troubleshooting

### Common Issues
1. **Port already in use**: Change PORT in .env
2. **API key invalid**: Check SAFEPACK_API_KEY
3. **OpenAI quota exceeded**: Check OpenAI billing
4. **CORS errors**: Check ALLOWED_ORIGINS

### Debug Mode
```bash
# Enable debug mode
export DEBUG=true
python -m src.api.main
```

### Logs
```bash
# View logs
tail -f logs/safepack.log

# Check API health
curl http://localhost:8000/health
```

## 📞 Support

For issues and questions:
1. Check logs for errors
2. Verify configuration
3. Test API endpoints
4. Contact support team
"""
    
    try:
        with open("DEPLOYMENT_GUIDE.md", "w") as f:
            f.write(guide_content)
        
        logger.info("✅ Deployment guide created")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error creating deployment guide: {e}")
        return False

def test_api():
    """Test the API deployment"""
    logger.info("🧪 Testing API deployment...")
    
    try:
        # Test health endpoint
        import requests
        import time
        
        # Wait for API to start
        time.sleep(5)
        
        response = requests.get("http://localhost:8000/health", timeout=10)
        
        if response.status_code == 200:
            logger.info("✅ API health check passed")
            return True
        else:
            logger.error(f"❌ API health check failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ API test failed: {e}")
        return False

def main():
    """Main deployment function"""
    logger.info("🚀 SafePack AI API Deployment")
    logger.info("=" * 50)
    
    # Check requirements
    if not check_requirements():
        logger.error("❌ Requirements check failed")
        return False
    
    # Install dependencies
    if not install_dependencies():
        logger.error("❌ Dependency installation failed")
        return False
    
    # Create configuration files
    create_env_file()
    create_startup_script()
    create_docker_config()
    create_deployment_guide()
    
    logger.info("✅ Deployment preparation complete!")
    logger.info("")
    logger.info("📋 Next Steps:")
    logger.info("1. Copy env.example to .env and configure")
    logger.info("2. Set your API keys in .env")
    logger.info("3. Run: ./start_api.sh")
    logger.info("4. Test: curl http://localhost:8000/health")
    logger.info("")
    logger.info("🔗 API Documentation: http://localhost:8000/docs")
    logger.info("📚 Deployment Guide: DEPLOYMENT_GUIDE.md")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
