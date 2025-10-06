# 🚀 SafePack AI Production Scraper

A comprehensive, production-grade scraper system for Greek safety regulations and EU directives.

## 📋 Overview

This scraper system automatically collects and processes legal documents from multiple sources to keep SafePack AI's recommendations up-to-date with the latest regulations.

### 🎯 **Sources Covered**

1. **ΦΕΚ (Greek Government Gazette)** - et.gr
   - Safety regulations
   - Workplace safety laws
   - Equipment requirements
   - Health and safety standards

2. **EUR-Lex (EU Directives)** - eur-lex.europa.eu
   - EU workplace safety directives
   - Health and safety regulations
   - Equipment standards
   - Emergency procedures

3. **Greek Ministry Websites**
   - Ministry of Health (moh.gov.gr)
   - Ministry of Labor (ypakp.gr)
   - EFKA (efka.gov.gr)

## 🏗️ **Architecture**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Scheduler     │───▶│   Scraper       │───▶│   Processor     │
│                 │    │                 │    │                 │
│ • Daily runs    │    │ • Multi-source  │    │ • Chunking      │
│ • Weekly runs   │    │ • Rate limiting │    │ • Cleaning      │
│ • Monthly runs  │    │ • Error handling│    │ • Metadata      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   RAG System    │
                       │                 │
                       │ • Vector DB     │
                       │ • Embeddings    │
                       │ • Retrieval     │
                       └─────────────────┘
```

## 🚀 **Quick Start**

### **1. Installation**

```bash
# Install dependencies
pip install -r requirements_scraper.txt

# Create data directories
mkdir -p data/scraped data/processed
```

### **2. Basic Usage**

```python
# Run the scraper
python production_scraper.py

# Process documents
python document_processor.py

# Test the system
python test_production_scraper.py
```

### **3. Scheduled Scraping**

```python
# Start the scheduler
python scraper_scheduler.py
```

## 📊 **Features**

### **🔍 Comprehensive Scraping**
- **Multi-source**: ΦΕΚ, EUR-Lex, Ministry websites
- **Smart keywords**: Safety-related terms in Greek and English
- **Rate limiting**: Respectful scraping with delays
- **Error handling**: Robust error recovery
- **Deduplication**: Avoid duplicate documents

### **📄 Document Processing**
- **Content cleaning**: Remove noise and formatting
- **Chunking**: Split documents into manageable pieces
- **Metadata extraction**: Legal references, dates, keywords
- **Language detection**: Greek/English content handling

### **⏰ Automated Scheduling**
- **Daily**: Critical sources (ΦΕΚ, EUR-Lex)
- **Weekly**: Ministry guidance updates
- **Monthly**: Comprehensive full scrape
- **Monitoring**: Logging and error tracking

### **🛡️ Production Ready**
- **Rate limiting**: Respectful to source websites
- **Error recovery**: Continues on failures
- **Logging**: Comprehensive logging system
- **Monitoring**: Track scraping success/failures
- **Data validation**: Quality checks on scraped content

## 📁 **File Structure**

```
SafePack AI/
├── production_scraper.py      # Main scraper
├── document_processor.py     # Document processing
├── scraper_scheduler.py      # Automated scheduling
├── test_production_scraper.py # Test suite
├── requirements_scraper.txt   # Dependencies
├── SCRAPER_README.md         # This file
└── data/
    ├── scraped/              # Raw scraped documents
    └── processed/            # Processed chunks
```

## 🔧 **Configuration**

### **Source Configuration**

```python
sources = {
    'fek': {
        'base_url': 'https://www.et.gr',
        'keywords': ['πρώτες βοήθειες', 'ασφάλεια εργασίας', ...]
    },
    'eur_lex': {
        'base_url': 'https://eur-lex.europa.eu',
        'keywords': ['workplace safety', 'first aid', ...]
    }
}
```

### **Rate Limiting**

```python
request_delays = {
    'fek': 2.0,        # 2 seconds between requests
    'eur_lex': 3.0,    # 3 seconds between requests
    'ministry': 1.5    # 1.5 seconds between requests
}
```

### **Chunking Configuration**

```python
chunk_size = 1000        # Characters per chunk
chunk_overlap = 200      # Overlap between chunks
min_chunk_size = 100     # Minimum chunk size
```

## 📈 **Monitoring & Logging**

### **Log Files**
- `scraper.log` - Scraper activity
- `scheduler.log` - Scheduler activity

### **Metrics Tracked**
- Documents scraped per source
- Processing time
- Error rates
- Content quality metrics
- Legal metadata extraction

### **Data Quality Checks**
- Content length validation
- Greek text detection
- Legal reference extraction
- Duplicate detection

## 🧪 **Testing**

### **Run Test Suite**

```bash
python test_production_scraper.py
```

### **Test Coverage**
- ✅ Basic scraping functionality
- ✅ Full scraping system
- ✅ Document processing
- ✅ Scheduler functionality
- ✅ Data quality checks
- ✅ File operations

## 📊 **Performance**

### **Expected Performance**
- **ΦΕΚ**: 10-20 documents per run
- **EUR-Lex**: 5-15 documents per run
- **Ministry**: 5-10 documents per run
- **Processing**: 1000+ chunks per hour
- **Storage**: ~1MB per 100 documents

### **Resource Usage**
- **Memory**: 50-100MB during scraping
- **CPU**: Low usage with async operations
- **Network**: Respectful rate limiting
- **Storage**: JSON files, ~1KB per document

## 🔒 **Best Practices**

### **Respectful Scraping**
- Rate limiting between requests
- Proper User-Agent headers
- Error handling and retries
- No aggressive scraping

### **Data Quality**
- Content validation
- Metadata extraction
- Duplicate removal
- Legal reference parsing

### **Error Handling**
- Graceful failure recovery
- Comprehensive logging
- Retry mechanisms
- Alert systems

## 🚀 **Deployment**

### **Local Development**
```bash
# Install dependencies
pip install -r requirements_scraper.txt

# Run scraper
python production_scraper.py

# Start scheduler
python scraper_scheduler.py
```

### **Production Deployment**
```bash
# Use systemd service
sudo systemctl start safepack-scraper

# Or use cron
0 6 * * * /path/to/python /path/to/scraper_scheduler.py
```

### **Docker Deployment**
```dockerfile
FROM python:3.11-slim
COPY requirements_scraper.txt .
RUN pip install -r requirements_scraper.txt
COPY . .
CMD ["python", "scraper_scheduler.py"]
```

## 📞 **Support**

### **Troubleshooting**
1. Check log files for errors
2. Verify network connectivity
3. Test individual sources
4. Check data directory permissions

### **Common Issues**
- **Rate limiting**: Increase delays between requests
- **Content parsing**: Check HTML structure changes
- **Storage**: Monitor disk space
- **Memory**: Reduce batch sizes

## 🎯 **Roadmap**

### **Phase 1: Core Functionality** ✅
- [x] Multi-source scraping
- [x] Document processing
- [x] Automated scheduling
- [x] Error handling

### **Phase 2: Advanced Features** 🔄
- [ ] PDF text extraction
- [ ] Advanced metadata extraction
- [ ] Content similarity detection
- [ ] Real-time updates

### **Phase 3: Production Scale** 📋
- [ ] Distributed scraping
- [ ] Advanced monitoring
- [ ] API integration
- [ ] Cloud deployment

---

**🎉 The SafePack AI Production Scraper is ready to keep your safety recommendations up-to-date with the latest Greek and EU regulations!**
