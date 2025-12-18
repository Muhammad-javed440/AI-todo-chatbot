/**
 * TaskCard component for displaying individual tasks.
 * Shows task details with actions for complete/delete.
 */
'use client';

import React from 'react';
import { Task } from '../../services/taskService';
import { CheckCircle2, Circle, Trash2, Calendar, Repeat, Edit2 } from 'lucide-react';
import clsx from 'clsx';
import { PriorityBadge } from '../ui/PriorityBadge';
import { TagList } from '../ui/TagList';

interface TaskCardProps {
  task: Task;
  onComplete: (id: string) => void;
  onDelete: (id: string) => void;
  onEdit?: (task: Task) => void;
  language: 'en' | 'ur';
}

export function TaskCard({ task, onComplete, onDelete, onEdit, language }: TaskCardProps) {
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

  const isOverdue = (dueDate: string) => {
    return new Date(dueDate) < new Date() && task.status === 'pending';
  };

  const formatDueDate = (dateString: string) => {
    const date = new Date(dateString);
    const today = new Date();
    const tomorrow = new Date(today);
    tomorrow.setDate(tomorrow.getDate() + 1);

    if (date.toDateString() === today.toDateString()) {
      return language === 'en' ? 'Today' : 'آج';
    } else if (date.toDateString() === tomorrow.toDateString()) {
      return language === 'en' ? 'Tomorrow' : 'کل';
    }

    return date.toLocaleDateString(language === 'ur' ? 'ur-PK' : 'en-US', {
      month: 'short',
      day: 'numeric',
    });
  };

  return (
    <div
      className={clsx(
        'group relative rounded-xl border-2 p-5 transition-all duration-300 transform hover:scale-[1.02] hover:shadow-2xl',
        isCompleted
          ? 'border-emerald-300 bg-gradient-to-br from-emerald-50 to-teal-50'
          : task.due_date && isOverdue(task.due_date)
          ? 'border-red-300 bg-red-50 animate-pulse'
          : 'border-gray-200 bg-white hover:border-indigo-300',
        isRTL && 'text-right'
      )}
      dir={isRTL ? 'rtl' : 'ltr'}
    >
      <div className="flex items-start gap-4">
        {/* Status Icon */}
        <button
          onClick={() => !isCompleted && onComplete(task.id)}
          className={clsx(
            'flex-shrink-0 transition-all duration-300 transform hover:scale-110',
            isCompleted
              ? 'text-emerald-500 cursor-default'
              : 'text-gray-300 hover:text-indigo-500 cursor-pointer'
          )}
          aria-label={isCompleted ? 'Completed' : 'Mark as complete'}
          disabled={isCompleted}
        >
          {isCompleted ? (
            <CheckCircle2 className="h-7 w-7 drop-shadow-lg" />
          ) : (
            <Circle className="h-7 w-7" />
          )}
        </button>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <h3
            className={clsx(
              'font-semibold text-lg leading-tight',
              isCompleted
                ? 'line-through text-gray-500'
                : 'text-gray-900'
            )}
          >
            {task.title}
          </h3>

          {task.priority && (
            <div className="mt-2">
              <PriorityBadge priority={task.priority} language={language} />
            </div>
          )}

          {task.description && (
            <p className={clsx(
              'mt-2 text-sm leading-relaxed',
              isCompleted ? 'text-gray-500' : 'text-gray-600'
            )}>
              {task.description}
            </p>
          )}

          {task.tags && task.tags.length > 0 && (
            <div className="mt-3">
              <TagList tags={task.tags} language={language} />
            </div>
          )}

          <div className="mt-3 flex items-center gap-3 text-xs font-medium flex-wrap">
            <time
              dateTime={task.created_at}
              className={clsx(
                'px-2 py-1 rounded-md',
                isCompleted
                  ? 'bg-emerald-100 text-emerald-700'
                  : 'bg-indigo-100 text-indigo-700'
              )}
            >
              {formatDate(task.created_at)}
            </time>

            {task.due_date && (
              <span
                className={clsx(
                  'px-2 py-1 rounded-md flex items-center gap-1',
                  isOverdue(task.due_date)
                    ? 'bg-red-100 text-red-700'
                    : 'bg-blue-100 text-blue-700'
                )}
              >
                <Calendar className="h-3 w-3" />
                {formatDueDate(task.due_date)}
                {isOverdue(task.due_date) && ` (${language === 'en' ? 'Overdue' : 'مدت ختم'})`}
              </span>
            )}

            {task.recurrence_frequency && (
              <span className="px-2 py-1 rounded-md bg-purple-100 text-purple-700 flex items-center gap-1">
                <Repeat className="h-3 w-3" />
                {language === 'en'
                  ? `${task.recurrence_frequency.charAt(0).toUpperCase() + task.recurrence_frequency.slice(1)}`
                  : task.recurrence_frequency === 'daily' ? 'روزانہ' : task.recurrence_frequency === 'weekly' ? 'ہفتہ وار' : 'ماہانہ'
                }
              </span>
            )}

            {task.completed_at && (
              <span className="px-2 py-1 rounded-md bg-emerald-100 text-emerald-700 flex items-center gap-1">
                <CheckCircle2 className="h-3 w-3" />
                {language === 'en' ? 'Completed' : 'مکمل'}
              </span>
            )}
          </div>
        </div>

        {/* Edit Button */}
        {onEdit && (
          <button
            onClick={() => onEdit(task)}
            className="flex-shrink-0 p-2 rounded-lg text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 transition-all duration-200 opacity-0 group-hover:opacity-100 transform hover:scale-110"
            aria-label="Edit task"
          >
            <Edit2 className="h-5 w-5" />
          </button>
        )}

        {/* Delete Button */}
        <button
          onClick={() => onDelete(task.id)}
          className="flex-shrink-0 p-2 rounded-lg text-gray-400 hover:text-red-600 hover:bg-red-50 transition-all duration-200 opacity-0 group-hover:opacity-100 transform hover:scale-110"
          aria-label="Delete task"
        >
          <Trash2 className="h-5 w-5" />
        </button>
      </div>
    </div>
  );
}
