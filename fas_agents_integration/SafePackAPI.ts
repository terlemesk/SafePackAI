/**
 * SafePack AI API Client
 * TypeScript client for FAS-Agents integration
 */

export interface ChatRequest {
  message: string;
  user_id?: string;
  session_id?: string;
  include_cost_analysis?: boolean;
  language?: string;
}

export interface ChatResponse {
  success: boolean;
  response: string;
  user_profile: any;
  recommendations: string;
  processing_time: number;
  session_id: string;
  timestamp: string;
  message_id: string;
}

export interface ChatMessage {
  id: string;
  message: string;
  response: string;
  timestamp: string;
  session_id: string;
  user_profile: any;
}

export interface ChatHistory {
  session_id: string;
  messages: ChatMessage[];
  total_messages: number;
  created_at: string;
  last_activity: string;
}

export interface ScrapingRequest {
  sources: string[];
  max_docs_per_source: number;
  keywords?: string[];
  force_update?: boolean;
}

export interface ScrapingResponse {
  success: boolean;
  message: string;
  documents_found: number;
  sources_scraped: string[];
  processing_time: number;
  timestamp: string;
  job_id: string;
}

export interface ScrapingStatus {
  job_id: string;
  status: string;
  progress: number;
  documents_found: number;
  sources_completed: string[];
  sources_remaining: string[];
  estimated_completion?: string;
  error_message?: string;
}

export interface RAGQuery {
  query: string;
  user_profile?: any;
  max_results?: number;
  similarity_threshold?: number;
  include_metadata?: boolean;
}

export interface RAGResult {
  document_id: string;
  title: string;
  content: string;
  similarity_score: number;
  metadata: any;
  source: string;
  url?: string;
}

export interface RAGResponse {
  success: boolean;
  query: string;
  results: RAGResult[];
  total_results: number;
  processing_time: number;
  timestamp: string;
}

export class SafePackAPI {
  private baseURL: string;
  private apiKey: string;

  constructor(baseURL: string, apiKey: string) {
    this.baseURL = baseURL;
    this.apiKey = apiKey;
  }

  // Chat API methods
  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    const response = await this.makeRequest('/api/chat/', {
      method: 'POST',
      body: JSON.stringify(request)
    });

    return response;
  }

  async getChatHistory(sessionId: string): Promise<ChatHistory> {
    const response = await this.makeRequest(`/api/chat/history/${sessionId}`);
    return response;
  }

  async clearChatHistory(sessionId: string): Promise<{ message: string }> {
    const response = await this.makeRequest(`/api/chat/history/${sessionId}`, {
      method: 'DELETE'
    });
    return response;
  }

  async getChatStats(): Promise<any> {
    const response = await this.makeRequest('/api/chat/stats');
    return response;
  }

  // Scraper API methods
  async triggerScraping(request: ScrapingRequest): Promise<ScrapingResponse> {
    const response = await this.makeRequest('/api/scraper/trigger', {
      method: 'POST',
      body: JSON.stringify(request)
    });

    return response;
  }

  async getScrapingStatus(jobId: string): Promise<ScrapingStatus> {
    const response = await this.makeRequest(`/api/scraper/status/${jobId}`);
    return response;
  }

  async listScrapingJobs(): Promise<any> {
    const response = await this.makeRequest('/api/scraper/jobs');
    return response;
  }

  async getScrapedDocuments(jobId: string, limit = 50, offset = 0): Promise<any> {
    const response = await this.makeRequest(`/api/scraper/documents/${jobId}?limit=${limit}&offset=${offset}`);
    return response;
  }

  async getAvailableSources(): Promise<any> {
    const response = await this.makeRequest('/api/scraper/sources');
    return response;
  }

  // RAG API methods
  async searchDocuments(query: RAGQuery): Promise<RAGResponse> {
    const response = await this.makeRequest('/api/rag/search', {
      method: 'POST',
      body: JSON.stringify(query)
    });

    return response;
  }

  async getDocument(documentId: string): Promise<any> {
    const response = await this.makeRequest(`/api/rag/documents/${documentId}`);
    return response;
  }

  async getDocumentChunks(documentId: string, limit = 10, offset = 0): Promise<any> {
    const response = await this.makeRequest(`/api/rag/chunks/${documentId}?limit=${limit}&offset=${offset}`);
    return response;
  }

  async getRAGStats(): Promise<any> {
    const response = await this.makeRequest('/api/rag/stats');
    return response;
  }

  async indexDocuments(): Promise<any> {
    const response = await this.makeRequest('/api/rag/index', {
      method: 'POST'
    });
    return response;
  }

  async findSimilarDocuments(documentId: string, maxResults = 5): Promise<any> {
    const response = await this.makeRequest(`/api/rag/similar/${documentId}?max_results=${maxResults}`);
    return response;
  }

  // Health check
  async healthCheck(): Promise<any> {
    const response = await this.makeRequest('/health');
    return response;
  }

  // Private helper method
  private async makeRequest(endpoint: string, options: RequestInit = {}): Promise<any> {
    const url = `${this.baseURL}${endpoint}`;
    
    const defaultOptions: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.apiKey}`
      }
    };

    const requestOptions = { ...defaultOptions, ...options };

    try {
      const response = await fetch(url, requestOptions);
      
      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API request failed for ${endpoint}:`, error);
      throw error;
    }
  }
}

// Export default instance
export default SafePackAPI;
