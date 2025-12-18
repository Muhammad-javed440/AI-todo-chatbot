/**
 * Main page for AI Todo Chatbot.
 * Combines chat interface with task list in a responsive layout.
 */
'use client';

import React, { useState } from 'react';
import { ChatInterface } from '../components/chat/ChatInterface';
import { TaskList } from '../components/tasks/TaskList';
import { TaskEditModal } from '../components/tasks/TaskEditModal';
import { useTasks } from '../hooks/useTasks';
import { Task, UpdateTaskRequest } from '../services/taskService';
import { Languages, Filter } from 'lucide-react';
import clsx from 'clsx';

export default function Home() {
  const [language, setLanguage] = useState<'en' | 'ur'>('en');
  const [filter, setFilter] = useState<'all' | 'pending' | 'completed'>('all');
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const { tasks, loading, error, completeTask, deleteTask, updateTask, refresh } = useTasks();
  const isRTL = language === 'ur';

  const translations = {
    en: {
      title: 'AI Todo Chatbot',
      subtitle: 'Manage your tasks with natural language',
      tasks: 'Tasks',
      all: 'All',
      pending: 'Pending',
      completed: 'Completed',
    },
    ur: {
      title: 'AI ٹو ڈو چیٹ بوٹ',
      subtitle: 'قدرتی زبان کے ساتھ اپنے کاموں کو منظم کریں',
      tasks: 'کام',
      all: 'تمام',
      pending: 'زیر التواء',
      completed: 'مکمل',
    },
  };

  const t = translations[language];

  const toggleLanguage = () => {
    setLanguage((prev) => (prev === 'en' ? 'ur' : 'en'));
  };

  const handleTaskCreated = () => {
    // Refresh task list when a new task is created via chat
    refresh();
  };

  const handleComplete = async (id: string) => {
    await completeTask(id);
  };

  const handleDelete = async (id: string) => {
    await deleteTask(id);
  };

  const handleEdit = (task: Task) => {
    setEditingTask(task);
  };

  const handleSaveEdit = async (id: string, updates: UpdateTaskRequest) => {
    await updateTask(id, updates);
    setEditingTask(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50">
      {/* Header */}
      <header className="sticky top-0 z-50 backdrop-blur-lg bg-white/80 shadow-lg border-b border-gray-200/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className={clsx('text-center sm:text-left', isRTL && 'sm:text-right')}>
              <h1 className="text-2xl sm:text-3xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
                {t.title}
              </h1>
              <p className="text-sm sm:text-base text-gray-600 mt-1">{t.subtitle}</p>
            </div>
            <button
              onClick={toggleLanguage}
              className="flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white font-medium shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200"
              aria-label="Toggle language"
            >
              <Languages className="h-5 w-5" />
              <span>{language === 'en' ? 'اردو' : 'English'}</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6 min-h-[calc(100vh-180px)]">
          {/* Chat Section */}
          <div className="h-[500px] xl:h-auto">
            <ChatInterface language={language} onTaskCreated={handleTaskCreated} />
          </div>

          {/* Tasks Section */}
          <div className="h-[500px] xl:h-auto flex flex-col bg-white/90 backdrop-blur-sm rounded-2xl shadow-2xl border border-gray-200/50 overflow-hidden">
            {/* Tasks Header */}
            <div className="bg-gradient-to-r from-indigo-500 to-purple-500 px-6 py-5">
              <div className="flex items-center justify-between mb-4">
                <h2 className={clsx('text-xl font-bold text-white flex items-center gap-2', isRTL && 'flex-row-reverse')}>
                  <Filter className="h-6 w-6" />
                  {t.tasks}
                </h2>
              </div>

              {/* Filter Tabs */}
              <div className="flex flex-wrap gap-2" dir={isRTL ? 'rtl' : 'ltr'}>
                {(['all', 'pending', 'completed'] as const).map((filterOption) => (
                  <button
                    key={filterOption}
                    onClick={() => setFilter(filterOption)}
                    className={clsx(
                      'px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 transform hover:scale-105',
                      filter === filterOption
                        ? 'bg-white text-indigo-600 shadow-lg'
                        : 'bg-white/20 text-white hover:bg-white/30 backdrop-blur-sm'
                    )}
                  >
                    {t[filterOption]}
                  </button>
                ))}
              </div>
            </div>

            {/* Tasks List */}
            <div className="flex-1 overflow-y-auto px-6 py-4 bg-gray-50/50">
              <TaskList
                tasks={tasks}
                loading={loading}
                error={error}
                onComplete={handleComplete}
                onDelete={handleDelete}
                onEdit={handleEdit}
                language={language}
                filter={filter}
              />
            </div>
          </div>
        </div>
      </main>

      {/* Task Edit Modal */}
      <TaskEditModal
        task={editingTask}
        isOpen={!!editingTask}
        onClose={() => setEditingTask(null)}
        onSave={handleSaveEdit}
        language={language}
      />
    </div>
  );
}
