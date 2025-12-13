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
        'flex gap-3 mb-4',
        isUser ? 'justify-end' : 'justify-start'
      )}
      dir={isRTL ? 'rtl' : 'ltr'}
    >
      {/* Avatar */}
      {!isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center">
          <Bot className="w-5 h-5 text-white" />
        </div>
      )}

      {/* Message Content */}
      <div
        className={clsx(
          'max-w-[70%] rounded-lg px-4 py-2',
          isUser
            ? 'bg-blue-600 text-white'
            : 'bg-gray-100 text-gray-900 border border-gray-200'
        )}
      >
        <p className={clsx('text-sm whitespace-pre-wrap', isRTL && 'text-right')}>
          {message.content}
        </p>
        {message.timestamp && (
          <p
            className={clsx(
              'text-xs mt-1',
              isUser ? 'text-blue-100' : 'text-gray-500',
              isRTL && 'text-right'
            )}
          >
            {formatTime(message.timestamp)}
          </p>
        )}
      </div>

      {/* User Avatar */}
      {isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-600 flex items-center justify-center">
          <User className="w-5 h-5 text-white" />
        </div>
      )}
    </div>
  );
}
