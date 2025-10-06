/**
 * SafePack AI Chat Component
 * React component for FAS-Agents integration
 */

import React, { useState, useEffect, useRef } from 'react';
import { SafePackAPI, ChatRequest, ChatResponse, ChatMessage } from './SafePackAPI';

interface SafePackChatProps {
  apiKey: string;
  baseURL: string;
  userId?: string;
  onError?: (error: string) => void;
  className?: string;
}

export const SafePackChat: React.FC<SafePackChatProps> = ({
  apiKey,
  baseURL,
  userId,
  onError,
  className = ''
}) => {
  const [api] = useState(new SafePackAPI(baseURL, apiKey));
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(`session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`);
  const [isConnected, setIsConnected] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Check connection on mount
  useEffect(() => {
    checkConnection();
  }, []);

  const checkConnection = async () => {
    try {
      await api.healthCheck();
      setIsConnected(true);
    } catch (error) {
      setIsConnected(false);
      onError?.(`Connection failed: ${error}`);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || loading || !isConnected) return;

    const userMessage = input.trim();
    setInput('');
    setLoading(true);

    // Add user message to chat
    const newUserMessage: ChatMessage = {
      id: `user_${Date.now()}`,
      message: userMessage,
      response: '',
      timestamp: new Date().toISOString(),
      session_id: sessionId,
      user_profile: {}
    };

    setMessages(prev => [...prev, newUserMessage]);

    try {
      const request: ChatRequest = {
        message: userMessage,
        user_id: userId,
        session_id: sessionId,
        include_cost_analysis: true,
        language: 'el'
      };

      const response: ChatResponse = await api.sendMessage(request);
      
      if (response.success) {
        // Add bot response to chat
        const botMessage: ChatMessage = {
          id: response.message_id,
          message: userMessage,
          response: response.response,
          timestamp: response.timestamp,
          session_id: response.session_id,
          user_profile: response.user_profile
        };

        setMessages(prev => [...prev, botMessage]);
      } else {
        throw new Error('Chat request failed');
      }
    } catch (error) {
      console.error('Chat error:', error);
      onError?.(`Chat error: ${error}`);
      
      // Add error message to chat
      const errorMessage: ChatMessage = {
        id: `error_${Date.now()}`,
        message: userMessage,
        response: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString(),
        session_id: sessionId,
        user_profile: {}
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  return (
    <div className={`safepack-chat ${className}`}>
      {/* Header */}
      <div className="chat-header">
        <div className="header-content">
          <h2>SafePack AI</h2>
          <p>Safety Equipment Recommendations</p>
        </div>
        <div className="header-status">
          <div className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}>
            {isConnected ? '🟢 Connected' : '🔴 Disconnected'}
          </div>
          <button onClick={clearChat} className="clear-button">
            Clear Chat
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="welcome-message">
            <h3>Welcome to SafePack AI!</h3>
            <p>Ask me about safety equipment requirements for your business or activity.</p>
            <div className="example-questions">
              <p><strong>Try asking:</strong></p>
              <ul>
                <li>"I run a hotel with 25 rooms and a pool. What safety equipment do I need?"</li>
                <li>"I manage an office building with 50 employees. What are the requirements?"</li>
                <li>"I'm going hiking to Mount Olympus. What should I bring?"</li>
              </ul>
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <div key={msg.id} className={`message ${msg.response ? 'bot' : 'user'}`}>
            <div className="message-content">
              {msg.message && (
                <div className="user-message">
                  <strong>You:</strong> {msg.message}
                </div>
              )}
              {msg.response && (
                <div className="bot-message">
                  <strong>SafePack AI:</strong>
                  <div dangerouslySetInnerHTML={{ __html: msg.response }} />
                </div>
              )}
            </div>
            <div className="message-timestamp">
              {new Date(msg.timestamp).toLocaleTimeString()}
            </div>
          </div>
        ))}
        
        {loading && (
          <div className="message bot">
            <div className="message-content">
              <div className="bot-message">
                <strong>SafePack AI:</strong>
                <div className="loading-indicator">
                  <span>Thinking</span>
                  <span className="loading-dots">...</span>
                </div>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input">
        <div className="input-container">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about safety equipment requirements..."
            disabled={loading || !isConnected}
            rows={1}
            className="message-input"
          />
          <button 
            onClick={sendMessage} 
            disabled={loading || !input.trim() || !isConnected}
            className="send-button"
          >
            {loading ? 'Sending...' : 'Send'}
          </button>
        </div>
        <div className="input-footer">
          <span className="session-info">Session: {sessionId}</span>
          <span className="message-count">{messages.length} messages</span>
        </div>
      </div>

      <style jsx>{`
        .safepack-chat {
          display: flex;
          flex-direction: column;
          height: 100%;
          max-height: 600px;
          border: 1px solid #e0e0e0;
          border-radius: 8px;
          background: white;
          box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }

        .chat-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 16px;
          border-bottom: 1px solid #e0e0e0;
          background: #f8f9fa;
        }

        .header-content h2 {
          margin: 0;
          color: #2c3e50;
          font-size: 1.2em;
        }

        .header-content p {
          margin: 4px 0 0 0;
          color: #666;
          font-size: 0.9em;
        }

        .header-status {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .status-indicator {
          font-size: 0.8em;
          padding: 4px 8px;
          border-radius: 4px;
        }

        .status-indicator.connected {
          background: #d4edda;
          color: #155724;
        }

        .status-indicator.disconnected {
          background: #f8d7da;
          color: #721c24;
        }

        .clear-button {
          padding: 4px 8px;
          background: #dc3545;
          color: white;
          border: none;
          border-radius: 4px;
          cursor: pointer;
          font-size: 0.8em;
        }

        .clear-button:hover {
          background: #c82333;
        }

        .chat-messages {
          flex: 1;
          overflow-y: auto;
          padding: 16px;
          display: flex;
          flex-direction: column;
          gap: 16px;
        }

        .welcome-message {
          text-align: center;
          color: #666;
          padding: 20px;
        }

        .welcome-message h3 {
          color: #2c3e50;
          margin-bottom: 8px;
        }

        .example-questions {
          margin-top: 16px;
          text-align: left;
        }

        .example-questions ul {
          list-style: none;
          padding: 0;
        }

        .example-questions li {
          padding: 8px;
          background: #f8f9fa;
          margin: 4px 0;
          border-radius: 4px;
          font-size: 0.9em;
        }

        .message {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        .message.user {
          align-items: flex-end;
        }

        .message.bot {
          align-items: flex-start;
        }

        .message-content {
          max-width: 80%;
          padding: 12px 16px;
          border-radius: 12px;
        }

        .message.user .message-content {
          background: #007bff;
          color: white;
        }

        .message.bot .message-content {
          background: #f8f9fa;
          color: #333;
          border: 1px solid #e0e0e0;
        }

        .user-message, .bot-message {
          margin: 4px 0;
        }

        .bot-message strong {
          color: #2c3e50;
        }

        .loading-indicator {
          display: flex;
          align-items: center;
          gap: 4px;
        }

        .loading-dots {
          animation: dots 1.5s infinite;
        }

        @keyframes dots {
          0%, 20% { opacity: 0; }
          50% { opacity: 1; }
          100% { opacity: 0; }
        }

        .message-timestamp {
          font-size: 0.8em;
          color: #999;
          margin-top: 4px;
        }

        .chat-input {
          padding: 16px;
          border-top: 1px solid #e0e0e0;
          background: #f8f9fa;
        }

        .input-container {
          display: flex;
          gap: 8px;
          align-items: flex-end;
        }

        .message-input {
          flex: 1;
          padding: 12px;
          border: 1px solid #ddd;
          border-radius: 6px;
          resize: none;
          font-family: inherit;
          font-size: 14px;
        }

        .message-input:focus {
          outline: none;
          border-color: #007bff;
        }

        .send-button {
          padding: 12px 20px;
          background: #007bff;
          color: white;
          border: none;
          border-radius: 6px;
          cursor: pointer;
          font-weight: 500;
        }

        .send-button:hover:not(:disabled) {
          background: #0056b3;
        }

        .send-button:disabled {
          background: #ccc;
          cursor: not-allowed;
        }

        .input-footer {
          display: flex;
          justify-content: space-between;
          margin-top: 8px;
          font-size: 0.8em;
          color: #666;
        }
      `}</style>
    </div>
  );
};

export default SafePackChat;
