/**
 * TaskCard component for displaying individual tasks.
 * Shows task details with actions for complete/delete.
 */
'use client';

import React from 'react';
import { Task } from '../../services/taskService';
import { CheckCircle2, Circle, Trash2 } from 'lucide-react';
import clsx from 'clsx';

interface TaskCardProps {
  task: Task;
  onComplete: (id: string) => void;
  onDelete: (id: string) => void;
  language: 'en' | 'ur';
}

export function TaskCard({ task, onComplete, onDelete, language }: TaskCardProps) {
  const isCompleted = task.status === 'completed';
  const isRTL = language === 'ur';

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString(language === 'ur' ? 'ur-PK' : 'en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div
      className={clsx(
        'group relative rounded-lg border p-4 transition-all hover:shadow-md',
        isCompleted ? 'border-green-200 bg-green-50' : 'border-gray-200 bg-white',
        isRTL && 'text-right'
      )}
      dir={isRTL ? 'rtl' : 'ltr'}
    >
      <div className="flex items-start gap-3">
        {/* Status Icon */}
        <button
          onClick={() => !isCompleted && onComplete(task.id)}
          className={clsx(
            'flex-shrink-0 transition-colors',
            isCompleted
              ? 'text-green-600 cursor-default'
              : 'text-gray-400 hover:text-green-600 cursor-pointer'
          )}
          aria-label={isCompleted ? 'Completed' : 'Mark as complete'}
          disabled={isCompleted}
        >
          {isCompleted ? (
            <CheckCircle2 className="h-5 w-5" />
          ) : (
            <Circle className="h-5 w-5" />
          )}
        </button>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <h3
            className={clsx(
              'font-medium text-gray-900',
              isCompleted && 'line-through text-gray-500'
            )}
          >
            {task.title}
          </h3>

          {task.description && (
            <p className="mt-1 text-sm text-gray-600">{task.description}</p>
          )}

          <div className="mt-2 flex items-center gap-3 text-xs text-gray-500">
            <time dateTime={task.created_at}>{formatDate(task.created_at)}</time>
            {task.completed_at && (
              <>
                <span>•</span>
                <span>{language === 'en' ? 'Completed' : 'مکمل'}</span>
              </>
            )}
          </div>
        </div>

        {/* Delete Button */}
        <button
          onClick={() => onDelete(task.id)}
          className="flex-shrink-0 text-gray-400 hover:text-red-600 transition-colors opacity-0 group-hover:opacity-100"
          aria-label="Delete task"
        >
          <Trash2 className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}
