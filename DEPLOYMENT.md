# 🚀 SafePack AI Deployment Guide

## 📋 Prerequisites

- Python 3.11 or higher
- OpenAI API key
- 4GB+ RAM recommended
- 2GB+ disk space

## 🛠️ Installation

### 1. Clone and Setup

```bash
# Navigate to project directory
cd "/Users/kostisterle/Desktop/FAS Chatbot"

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env.example .env
# Edit .env with your OpenAI API key
```

### 2. Configure Environment

Edit `.env` file with your settings:

```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional (defaults provided)
OPENAI_MODEL=gpt-4-turbo-preview
CHROMA_PERSIST_DIRECTORY=./data/vector_db
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

### 3. Initialize Database

```bash
# Set up initial legal documents
python scripts/setup_documents.py
```

## 🚀 Running the Application

### Development Mode

```bash
# Start the server
python start_server.py

# Or directly with uvicorn
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
# Using gunicorn (recommended for production)
pip install gunicorn
gunicorn src.api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 🌐 Accessing the Application

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Chat Interface**: Open `frontend/index.html` in your browser
- **API Endpoints**: http://localhost:8000/

## 📊 API Endpoints

### Core Endpoints

- `POST /recommend` - Get safety recommendations
- `POST /chat` - Interactive chat interface
- `POST /search` - Search legal documents
- `GET /health` - Health check
- `GET /stats` - System statistics

### Example API Usage

```bash
# Get recommendations
curl -X POST "http://localhost:8000/recommend" \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "I run a hotel with 25 rooms and a pool in Rhodes",
    "include_cost_analysis": true,
    "include_product_suggestions": true
  }'

# Chat interface
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What safety equipment do I need for my hotel?",
    "conversation_id": "test123"
  }'
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `OPENAI_MODEL` | OpenAI model to use | `gpt-4-turbo-preview` |
| `CHROMA_PERSIST_DIRECTORY` | Vector database location | `./data/vector_db` |
| `DEBUG` | Debug mode | `True` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Database Configuration

The application uses:
- **ChromaDB** for vector storage (local files)
- **SQLite** for metadata (development)
- **PostgreSQL** (production recommended)

## 🐳 Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "start_server.py"]
```

### Docker Compose

```yaml
version: '3.8'
services:
  safepack-ai:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DEBUG=False
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

## 🔒 Security Considerations

### Production Security

1. **API Keys**: Never commit API keys to version control
2. **CORS**: Configure CORS appropriately for your domain
3. **Rate Limiting**: Implement rate limiting for production
4. **HTTPS**: Use HTTPS in production
5. **Authentication**: Add authentication for sensitive endpoints

### Environment Security

```bash
# Production environment variables
DEBUG=False
HOST=127.0.0.1  # Bind to localhost only
CORS_ORIGINS=["https://yourdomain.com"]
RATE_LIMIT_PER_MINUTE=60
```

## 📈 Monitoring and Logging

### Health Monitoring

```bash
# Check application health
curl http://localhost:8000/health

# Get system statistics
curl http://localhost:8000/stats
```

### Logging

Logs are written to:
- Console (development)
- `./logs/safepack_ai.log` (production)

Configure log level in `.env`:
```bash
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
```

## 🔄 Updates and Maintenance

### Updating Documents

```bash
# Re-run document setup
python scripts/setup_documents.py

# Or manually add new documents to data/raw/
```

### Database Maintenance

```bash
# Reset vector database (WARNING: deletes all data)
python -c "from src.rag.vector_store import VectorStore; VectorStore().reset_collection()"
```

## 🆘 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   ```
   Error: OpenAI API key not found
   Solution: Set OPENAI_API_KEY in .env file
   ```

2. **Port Already in Use**
   ```
   Error: Port 8000 is already in use
   Solution: Change PORT in .env or kill existing process
   ```

3. **Vector Database Error**
   ```
   Error: ChromaDB connection failed
   Solution: Check CHROMA_PERSIST_DIRECTORY permissions
   ```

4. **Memory Issues**
   ```
   Error: Out of memory
   Solution: Reduce chunk size or increase server RAM
   ```

### Debug Mode

Enable debug mode for detailed logging:
```bash
DEBUG=True
LOG_LEVEL=DEBUG
```

## 📞 Support

For issues and questions:
- Check the logs in `./logs/safepack_ai.log`
- Review API documentation at `/docs`
- Test individual components with the test suite

## 🎯 Performance Optimization

### Production Optimizations

1. **Caching**: Implement Redis caching for frequent queries
2. **Load Balancing**: Use multiple worker processes
3. **Database**: Use PostgreSQL for production metadata
4. **CDN**: Serve static files through CDN
5. **Monitoring**: Set up application monitoring (e.g., Sentry)

### Scaling Considerations

- **Horizontal Scaling**: Multiple server instances
- **Database Scaling**: Separate vector database server
- **API Rate Limits**: Implement proper rate limiting
- **Caching Strategy**: Cache frequent legal document queries
