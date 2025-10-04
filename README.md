# 🧠 SafePack AI — Regulation-Aware Safety Recommendation Chatbot

**Built for:** [FirstAidShop.gr](https://firstaidshop.gr)
**Goal:** Help individuals and businesses automatically discover required and recommended first-aid and safety kits according to Greek laws and real-world use cases.

## 🏗️ Project Structure

```
safepack-ai/
├── src/
│   ├── perception/          # User classification and risk profiling
│   ├── rag/                # Document processing and vector storage
│   ├── reasoning/          # GPT-based compliance matching
│   ├── api/                # FastAPI backend
│   ├── scrapers/           # Legal document scrapers
│   └── utils/              # Shared utilities
├── data/
│   ├── raw/                # Raw scraped documents
│   ├── processed/          # Cleaned and chunked documents
│   └── vector_db/          # Vector database storage
├── frontend/               # Chat interface
├── tests/                  # Test cases
├── config/                 # Configuration files
└── docs/                   # Documentation
```

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Run the development server:**
   ```bash
   python -m src.api.main
   ```

4. **Access the chat interface:**
   ```
   http://localhost:8000/chat
   ```

## 🧩 Core Components

### 1. 📍 Perception Layer
- Classifies user types (individual/business)
- Identifies risk profiles and regulatory contexts
- Extracts key information from natural language

### 2. 📚 RAG System
- Processes Greek legal documents (ΦΕΚ)
- Creates searchable vector embeddings
- Retrieves relevant regulations for queries

### 3. 🔍 Reasoning Engine
- Matches user profiles to legal requirements
- Generates compliance recommendations
- Provides legal citations and explanations

### 4. 🔌 API Layer
- RESTful endpoints for recommendations
- Chat interface integration
- Product linking to FirstAidShop.gr

## 📋 Development Phases

- [x] **Phase 1:** Project setup and core architecture
- [ ] **Phase 2:** MVP with manual legal document ingestion
- [ ] **Phase 3:** Automated scraping and real-time updates
- [ ] **Phase 4:** Advanced features and enterprise integration

## 🛠️ Tech Stack

- **Backend:** FastAPI, Python 3.11+
- **AI/ML:** OpenAI GPT-4, LangChain, ChromaDB
- **Scraping:** Playwright, BeautifulSoup, pdfplumber
- **Frontend:** React, TypeScript
- **Database:** SQLite (dev), PostgreSQL (prod)
- **Deployment:** Docker, Railway/Vercel

## 📄 License

Proprietary - Built for FirstAidShop.gr
