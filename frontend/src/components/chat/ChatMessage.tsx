/**
 * ChatMessage component for displaying individual chat messages.
 * Supports user and assistant messages with RTL text.
 */
'use client';

import React from 'react';
import { ChatMessage as ChatMessageType } from '../../services/chatService';
import { User, Bot } from 'lucide-react';
import clsx from 'clsx';

interface ChatMessageProps {
  message: ChatMessageType;
  language: 'en' | 'ur';
}

export function ChatMessage({ message, language }: ChatMessageProps) {
  const isUser = message.role === 'user';
  const isRTL = language === 'ur';

  const formatTime = (timestamp?: string) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString(language === 'ur' ? 'ur-PK' : 'en-US', {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div
      className={clsx(
        'flex gap-3 animate-fade-in',
        isUser ? 'justify-end' : 'justify-start'
      )}
      dir={isRTL ? 'rtl' : 'ltr'}
    >
      {/* Avatar */}
      {!isUser && (
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center shadow-lg ring-2 ring-indigo-100">
          <Bot className="w-6 h-6 text-white" />
        </div>
      )}

      {/* Message Content */}
      <div
        className={clsx(
          'max-w-[75%] sm:max-w-[70%] rounded-2xl px-5 py-3 shadow-lg',
          isUser
            ? 'bg-gradient-to-br from-indigo-500 to-purple-500 text-white'
            : 'bg-white border-2 border-gray-100 text-gray-900'
        )}
      >
        <p className={clsx('text-sm leading-relaxed whitespace-pre-wrap', isRTL && 'text-right')}>
          {message.content}
        </p>
        {message.timestamp && (
          <p
            className={clsx(
              'text-xs mt-2 font-medium',
              isUser ? 'text-indigo-100' : 'text-gray-500',
              isRTL && 'text-right'
            )}
          >
            {formatTime(message.timestamp)}
          </p>
        )}
      </div>

      {/* User Avatar */}
      {isUser && (
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-gradient-to-br from-emerald-400 to-cyan-500 flex items-center justify-center shadow-lg ring-2 ring-emerald-100">
          <User className="w-6 h-6 text-white" />
        </div>
      )}
    </div>
  );
}
