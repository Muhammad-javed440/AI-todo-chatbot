/**
 * ChatInterface component for conversational task management.
 * Provides input field and message history display.
 */
'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useChat } from '../../hooks/useChat';
import { ChatMessage } from './ChatMessage';
import { Send, Loader2 } from 'lucide-react';
import clsx from 'clsx';

interface ChatInterfaceProps {
  language: 'en' | 'ur';
  onTaskCreated?: () => void;
}

export function ChatInterface({ language, onTaskCreated }: ChatInterfaceProps) {
  const { messages, loading, error, sendMessage } = useChat();
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const isRTL = language === 'ur';

  const translations = {
    en: {
      placeholder: 'Type your message... (e.g., "Create a task to buy groceries")',
      send: 'Send',
      welcome: 'Welcome! How can I help you manage your tasks today?',
      error: 'Error sending message',
    },
    ur: {
      placeholder: 'اپنا پیغام لکھیں... (مثال: "گروسری خریدنے کا کام بنائیں")',
      send: 'بھیجیں',
      welcome: 'خوش آمدید! آج میں آپ کے کاموں کو منظم کرنے میں کیسے مدد کر سکتا ہوں؟',
      error: 'پیغام بھیجنے میں خرابی',
    },
  };

  const t = translations[language];

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const message = input.trim();
    setInput('');

    const response = await sendMessage(message);

    // If task was created, notify parent to refresh task list
    if (response?.intent === 'CREATE_TASK' && response?.success && onTaskCreated) {
      onTaskCreated();
    }
  };

  return (
    <div className="flex flex-col h-full bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-200">
        <h2 className={clsx('text-lg font-semibold text-gray-900', isRTL && 'text-right')}>
          {language === 'en' ? 'AI Assistant' : 'AI معاون'}
        </h2>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-4" dir={isRTL ? 'rtl' : 'ltr'}>
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full">
            <p className={clsx('text-gray-500 text-center', isRTL && 'text-right')}>
              {t.welcome}
            </p>
          </div>
        )}

        {messages.map((message, index) => (
          <ChatMessage key={index} message={message} language={language} />
        ))}

        {loading && (
          <div className="flex items-center gap-2 text-gray-500 mb-4">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span className="text-sm">
              {language === 'en' ? 'Thinking...' : 'سوچ رہا ہے...'}
            </span>
          </div>
        )}

        {error && (
          <div className="rounded-lg bg-red-50 p-3 text-red-800 mb-4" dir={isRTL ? 'rtl' : 'ltr'}>
            <p className="text-sm">{t.error}: {error}</p>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="px-6 py-4 border-t border-gray-200">
        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={t.placeholder}
            disabled={loading}
            className={clsx(
              'flex-1 rounded-lg border border-gray-300 px-4 py-2 text-sm',
              'focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent',
              'disabled:bg-gray-50 disabled:text-gray-500',
              isRTL && 'text-right'
            )}
            dir={isRTL ? 'rtl' : 'ltr'}
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className={clsx(
              'px-4 py-2 rounded-lg bg-blue-600 text-white font-medium',
              'hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2',
              'disabled:bg-gray-300 disabled:cursor-not-allowed',
              'transition-colors flex items-center gap-2'
            )}
          >
            {loading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Send className="h-4 w-4" />
            )}
            <span>{t.send}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
