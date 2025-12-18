/**
 * TaskList component for displaying a list of tasks.
 * Groups tasks by status and provides filtering.
 */
'use client';

import React, { useMemo } from 'react';
import { Task } from '../../services/taskService';
import { TaskCard } from './TaskCard';
import { Loader2 } from 'lucide-react';
import clsx from 'clsx';

interface TaskListProps {
  tasks: Task[];
  loading?: boolean;
  error?: string | null;
  onComplete: (id: string) => void;
  onDelete: (id: string) => void;
  onEdit?: (task: Task) => void;
  language: 'en' | 'ur';
  filter?: 'all' | 'pending' | 'completed';
}

export function TaskList({
  tasks,
  loading,
  error,
  onComplete,
  onDelete,
  onEdit,
  language,
  filter = 'all',
}: TaskListProps) {
  const isRTL = language === 'ur';

  // Filter tasks based on status
  const filteredTasks = useMemo(() => {
    if (filter === 'all') return tasks;
    return tasks.filter((task) => task.status === filter);
  }, [tasks, filter]);

  // Group tasks by status
  const { pending, completed } = useMemo(() => {
    return {
      pending: filteredTasks.filter((t) => t.status === 'pending'),
      completed: filteredTasks.filter((t) => t.status === 'completed'),
    };
  }, [filteredTasks]);

  const translations = {
    en: {
      pending: 'Pending Tasks',
      completed: 'Completed Tasks',
      noTasks: 'No tasks yet',
      noTasksDesc: 'Start a conversation to create your first task!',
      loading: 'Loading tasks...',
      error: 'Error loading tasks',
    },
    ur: {
      pending: 'زیر التواء کام',
      completed: 'مکمل کام',
      noTasks: 'ابھی کوئی کام نہیں',
      noTasksDesc: 'اپنا پہلا کام بنانے کے لیے بات چیت شروع کریں!',
      loading: 'کام لوڈ ہو رہے ہیں...',
      error: 'کام لوڈ کرنے میں خرابی',
    },
  };

  const t = translations[language];

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
        <span className={clsx('ml-3 text-gray-600', isRTL && 'mr-3 ml-0')}>
          {t.loading}
        </span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg bg-red-50 p-4 text-red-800" dir={isRTL ? 'rtl' : 'ltr'}>
        <p className="font-medium">{t.error}</p>
        <p className="mt-1 text-sm">{error}</p>
      </div>
    );
  }

  if (filteredTasks.length === 0) {
    return (
      <div className="text-center py-12" dir={isRTL ? 'rtl' : 'ltr'}>
        <p className="text-lg font-medium text-gray-900">{t.noTasks}</p>
        <p className="mt-2 text-sm text-gray-600">{t.noTasksDesc}</p>
      </div>
    );
  }

  return (
    <div className="space-y-6" dir={isRTL ? 'rtl' : 'ltr'}>
      {/* Pending Tasks */}
      {(filter === 'all' || filter === 'pending') && pending.length > 0 && (
        <div>
          <h2 className="mb-3 text-sm font-semibold text-gray-700">
            {t.pending} ({pending.length})
          </h2>
          <div className="space-y-2">
            {pending.map((task) => (
              <TaskCard
                key={task.id}
                task={task}
                onComplete={onComplete}
                onDelete={onDelete}
                onEdit={onEdit}
                language={language}
              />
            ))}
          </div>
        </div>
      )}

      {/* Completed Tasks */}
      {(filter === 'all' || filter === 'completed') && completed.length > 0 && (
        <div>
          <h2 className="mb-3 text-sm font-semibold text-gray-700">
            {t.completed} ({completed.length})
          </h2>
          <div className="space-y-2">
            {completed.map((task) => (
              <TaskCard
                key={task.id}
                task={task}
                onComplete={onComplete}
                onDelete={onDelete}
                onEdit={onEdit}
                language={language}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
