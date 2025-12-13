/**
 * Chat API service for natural language task management.
 * Communicates with the AI backend for conversational interactions.
 */
import axios, { AxiosInstance } from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
  language?: 'en' | 'ur';
}

export interface ChatRequest {
  message: string;
  conversation_history?: Array<{ role: string; content: string }>;
}

export interface ChatResponse {
  response: string;
  intent: string;
  success: boolean;
  data?: any;
}

class ChatService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: `${API_BASE_URL}/api`,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  /**
   * Send a chat message and get AI response.
   */
  async sendMessage(
    message: string,
    conversationHistory?: ChatMessage[]
  ): Promise<ChatResponse> {
    const history = conversationHistory?.map((msg) => ({
      role: msg.role,
      content: msg.content,
    }));

    const response = await this.api.post<ChatResponse>('/chat/message', {
      message,
      conversation_history: history,
    });

    return response.data;
  }

  /**
   * Check chat service health.
   */
  async checkHealth(): Promise<{ status: string; service: string }> {
    const response = await this.api.get('/chat/health');
    return response.data;
  }
}

// Export singleton instance
export const chatService = new ChatService();
