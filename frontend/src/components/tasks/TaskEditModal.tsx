'use client';

import React, { useState, useEffect } from 'react';
import { X, Save } from 'lucide-react';
import clsx from 'clsx';
import { Task, UpdateTaskRequest } from '../../services/taskService';
import { PriorityBadge } from '../ui/PriorityBadge';
import { TagList } from '../ui/TagList';
import { DatePicker } from '../ui/DatePicker';
import { RecurrenceSelector } from '../ui/RecurrenceSelector';

interface TaskEditModalProps {
  task: Task | null;
  isOpen: boolean;
  onClose: () => void;
  onSave: (id: string, updates: UpdateTaskRequest) => void;
  language: 'en' | 'ur';
}

export function TaskEditModal({ task, isOpen, onClose, onSave, language }: TaskEditModalProps) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState<'high' | 'medium' | 'low' | undefined>();
  const [tags, setTags] = useState<string[]>([]);
  const [tagInput, setTagInput] = useState('');
  const [dueDate, setDueDate] = useState<string | undefined>();
  const [recurrence, setRecurrence] = useState<{
    frequency: 'daily' | 'weekly' | 'monthly';
    interval: number;
    endDate?: string;
  } | undefined>();

  const isRTL = language === 'ur';

  const translations = {
    en: {
      editTask: 'Edit Task',
      title: 'Title',
      description: 'Description (optional)',
      priority: 'Priority',
      noPriority: 'No priority',
      high: 'High',
      medium: 'Medium',
      low: 'Low',
      tags: 'Tags',
      addTag: 'Press Enter to add tag',
      dueDate: 'Due Date',
      recurrence: 'Repeat',
      enableRecurrence: 'Make this a recurring task',
      save: 'Save Changes',
      cancel: 'Cancel',
    },
    ur: {
      editTask: 'کام میں ترمیم کریں',
      title: 'عنوان',
      description: 'تفصیل (اختیاری)',
      priority: 'ترجیح',
      noPriority: 'کوئی ترجیح نہیں',
      high: 'اعلیٰ',
      medium: 'درمیانہ',
      low: 'کم',
      tags: 'ٹیگز',
      addTag: 'ٹیگ شامل کرنے کے لیے Enter دبائیں',
      dueDate: 'آخری تاریخ',
      recurrence: 'دوبارہ کریں',
      enableRecurrence: 'اسے بار بار ہونے والا کام بنائیں',
      save: 'تبدیلیاں محفوظ کریں',
      cancel: 'منسوخ کریں',
    },
  };

  const t = translations[language];

  // Initialize form when task changes
  useEffect(() => {
    if (task) {
      setTitle(task.title);
      setDescription(task.description || '');
      setPriority(task.priority);
      setTags(task.tags || []);
      setDueDate(task.due_date ? task.due_date.split('T')[0] : undefined);

      if (task.recurrence_frequency) {
        setRecurrence({
          frequency: task.recurrence_frequency,
          interval: task.recurrence_interval || 1,
          endDate: task.recurrence_end_date ? task.recurrence_end_date.split('T')[0] : undefined,
        });
      } else {
        setRecurrence(undefined);
      }
    }
  }, [task]);

  const handleAddTag = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && tagInput.trim()) {
      e.preventDefault();
      if (!tags.includes(tagInput.trim()) && tags.length < 10) {
        setTags([...tags, tagInput.trim()]);
        setTagInput('');
      }
    }
  };

  const handleRemoveTag = (tagToRemove: string) => {
    setTags(tags.filter((tag) => tag !== tagToRemove));
  };

  const handleSave = () => {
    if (!task) return;

    const updates: UpdateTaskRequest = {
      title: title.trim(),
      description: description.trim() || undefined,
      priority,
      tags,
      due_date: dueDate ? `${dueDate}T00:00:00Z` : undefined,
      recurrence_frequency: recurrence?.frequency,
      recurrence_interval: recurrence?.interval,
      recurrence_end_date: recurrence?.endDate ? `${recurrence.endDate}T00:00:00Z` : undefined,
    };

    onSave(task.id, updates);
    onClose();
  };

  if (!isOpen || !task) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div
        className={clsx(
          'bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto',
          isRTL && 'text-right'
        )}
        dir={isRTL ? 'rtl' : 'ltr'}
      >
        {/* Header */}
        <div className="sticky top-0 bg-gradient-to-r from-indigo-500 to-purple-500 px-6 py-4 flex items-center justify-between">
          <h2 className="text-xl font-bold text-white">{t.editTask}</h2>
          <button
            onClick={onClose}
            className="p-2 rounded-lg hover:bg-white/20 transition-colors"
            aria-label="Close"
          >
            <X className="h-5 w-5 text-white" />
          </button>
        </div>

        {/* Form */}
        <div className="p-6 space-y-6">
          {/* Title */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">{t.title}</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full px-4 py-2 rounded-lg border-2 border-gray-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              required
            />
          </div>

          {/* Description */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">{t.description}</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={3}
              className="w-full px-4 py-2 rounded-lg border-2 border-gray-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none"
            />
          </div>

          {/* Priority */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">{t.priority}</label>
            <div className="flex gap-2">
              <button
                onClick={() => setPriority(undefined)}
                className={clsx(
                  'px-4 py-2 rounded-lg text-sm font-medium transition-all',
                  !priority
                    ? 'bg-gray-300 text-gray-700'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                )}
              >
                {t.noPriority}
              </button>
              {(['high', 'medium', 'low'] as const).map((p) => (
                <button
                  key={p}
                  onClick={() => setPriority(p)}
                  className={clsx(
                    'px-4 py-2 rounded-lg text-sm font-medium transition-all',
                    priority === p
                      ? p === 'high' ? 'bg-red-500 text-white' :
                        p === 'medium' ? 'bg-yellow-500 text-white' :
                        'bg-green-500 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  )}
                >
                  {t[p]}
                </button>
              ))}
            </div>
          </div>

          {/* Tags */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">{t.tags}</label>
            {tags.length > 0 && (
              <div className="mb-2">
                <TagList tags={tags} language={language} onRemove={handleRemoveTag} editable />
              </div>
            )}
            <input
              type="text"
              value={tagInput}
              onChange={(e) => setTagInput(e.target.value)}
              onKeyDown={handleAddTag}
              placeholder={t.addTag}
              className="w-full px-4 py-2 rounded-lg border-2 border-gray-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              disabled={tags.length >= 10}
            />
          </div>

          {/* Due Date */}
          <DatePicker
            value={dueDate}
            onChange={setDueDate}
            label={t.dueDate}
            language={language}
          />

          {/* Recurrence */}
          <div>
            <label className="flex items-center gap-2 mb-3">
              <input
                type="checkbox"
                checked={!!recurrence}
                onChange={(e) => setRecurrence(e.target.checked ? { frequency: 'daily', interval: 1 } : undefined)}
                className="w-4 h-4 rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
              />
              <span className="text-sm font-medium text-gray-700">{t.enableRecurrence}</span>
            </label>

            {recurrence && (
              <RecurrenceSelector
                value={recurrence}
                onChange={setRecurrence}
                language={language}
              />
            )}
          </div>
        </div>

        {/* Actions */}
        <div className="sticky bottom-0 bg-gray-50 px-6 py-4 flex gap-3 justify-end border-t">
          <button
            onClick={onClose}
            className="px-6 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-700 font-medium transition-colors"
          >
            {t.cancel}
          </button>
          <button
            onClick={handleSave}
            disabled={!title.trim()}
            className="px-6 py-2 rounded-lg bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white font-medium shadow-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center gap-2"
          >
            <Save className="h-4 w-4" />
            {t.save}
          </button>
        </div>
      </div>
    </div>
  );
}
