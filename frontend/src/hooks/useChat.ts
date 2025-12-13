/**
 * Custom hook for chat functionality.
 * Manages conversation state and AI interactions.
 */
'use client';

import { useState, useCallback } from 'react';
import { chatService, ChatMessage, ChatResponse } from '../services/chatService';

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * Send a message to the AI assistant.
   */
  const sendMessage = useCallback(async (content: string): Promise<ChatResponse | null> => {
    try {
      setLoading(true);
      setError(null);

      // Add user message to history
      const userMessage: ChatMessage = {
        role: 'user',
        content,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, userMessage]);

      // Send to AI
      const response = await chatService.sendMessage(content, messages);

      // Add AI response to history
      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMessage]);

      return response;
    } catch (err: any) {
      setError(err.message || 'Failed to send message');
      console.error('Error sending message:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, [messages]);

  /**
   * Clear conversation history.
   */
  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  /**
   * Delete a specific message.
   */
  const deleteMessage = useCallback((index: number) => {
    setMessages((prev) => prev.filter((_, i) => i !== index));
  }, []);

  return {
    messages,
    loading,
    error,
    sendMessage,
    clearMessages,
    deleteMessage,
  };
}
