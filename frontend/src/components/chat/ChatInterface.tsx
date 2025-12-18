/**
 * ChatInterface component for conversational task management.
 * Provides input field and message history display.
 */
'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useChat } from '../../hooks/useChat';
import { useVoiceInput } from '../../hooks/useVoiceInput';
import { ChatMessage } from './ChatMessage';
import { Send, Loader2, Mic, MicOff } from 'lucide-react';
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

  const { isListening, transcript, toggleListening, isSupported } = useVoiceInput({
    language,
    onTranscript: (text) => {
      setInput(text);
    },
  });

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
    <div className="flex flex-col h-full bg-white/90 backdrop-blur-sm rounded-2xl shadow-2xl border border-gray-200/50 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-500 to-purple-500 px-6 py-5">
        <h2 className={clsx('text-xl font-bold text-white flex items-center gap-2', isRTL && 'flex-row-reverse')}>
          <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
          {language === 'en' ? 'AI Assistant' : 'AI معاون'}
        </h2>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-6 bg-gray-50/50 space-y-4" dir={isRTL ? 'rtl' : 'ltr'}>
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md">
              <div className="w-20 h-20 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Send className="w-10 h-10 text-indigo-600" />
              </div>
              <p className="text-gray-600 text-lg font-medium">
                {t.welcome}
              </p>
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <ChatMessage key={index} message={message} language={language} />
        ))}

        {loading && (
          <div className="flex items-center gap-3 text-indigo-600 mb-4 p-4 bg-indigo-50 rounded-xl">
            <Loader2 className="h-5 w-5 animate-spin" />
            <span className="text-sm font-medium">
              {language === 'en' ? 'Thinking...' : 'سوچ رہا ہے...'}
            </span>
          </div>
        )}

        {error && (
          <div className="rounded-xl bg-red-50 p-4 text-red-800 mb-4 border-l-4 border-red-500" dir={isRTL ? 'rtl' : 'ltr'}>
            <p className="text-sm font-medium">{t.error}: {error}</p>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="px-6 py-4 bg-white border-t border-gray-200/50">
        {/* Voice transcript display */}
        {isListening && (
          <div className="mb-2 px-4 py-2 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700 animate-pulse">
            {language === 'en' ? 'Listening...' : 'سن رہا ہے...'}
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex gap-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={t.placeholder}
            disabled={loading}
            className={clsx(
              'flex-1 rounded-xl border-2 border-gray-200 px-5 py-3 text-sm',
              'focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent',
              'disabled:bg-gray-50 disabled:text-gray-400',
              'placeholder:text-gray-400 transition-all duration-200',
              isRTL && 'text-right'
            )}
            dir={isRTL ? 'rtl' : 'ltr'}
          />

          {/* Voice Button */}
          {isSupported && (
            <button
              type="button"
              onClick={toggleListening}
              className={clsx(
                'px-4 py-3 rounded-xl font-semibold transition-all duration-200 flex items-center gap-2 shadow-lg',
                isListening
                  ? 'bg-red-500 hover:bg-red-600 text-white animate-pulse'
                  : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
              )}
              aria-label={isListening ? 'Stop listening' : 'Start voice input'}
            >
              {isListening ? <MicOff className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
            </button>
          )}

          {/* Send Button */}
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className={clsx(
              'px-6 py-3 rounded-xl bg-gradient-to-r from-indigo-500 to-purple-500 text-white font-semibold',
              'hover:from-indigo-600 hover:to-purple-600 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2',
              'disabled:from-gray-300 disabled:to-gray-300 disabled:cursor-not-allowed',
              'transition-all duration-200 flex items-center gap-2 shadow-lg hover:shadow-xl transform hover:scale-105'
            )}
          >
            {loading ? (
              <Loader2 className="h-5 w-5 animate-spin" />
            ) : (
              <Send className="h-5 w-5" />
            )}
            <span className="hidden sm:inline">{t.send}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
