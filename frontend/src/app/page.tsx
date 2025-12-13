/**
 * Main page for AI Todo Chatbot.
 * Combines chat interface with task list in a responsive layout.
 */
'use client';

import React, { useState } from 'react';
import { ChatInterface } from '../components/chat/ChatInterface';
import { TaskList } from '../components/tasks/TaskList';
import { useTasks } from '../hooks/useTasks';
import { Languages, Filter } from 'lucide-react';
import clsx from 'clsx';

export default function Home() {
  const [language, setLanguage] = useState<'en' | 'ur'>('en');
  const [filter, setFilter] = useState<'all' | 'pending' | 'completed'>('all');
  const { tasks, loading, error, completeTask, deleteTask, refresh } = useTasks();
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

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className={clsx(isRTL && 'text-right')}>
              <h1 className="text-2xl font-bold text-gray-900">{t.title}</h1>
              <p className="text-sm text-gray-600 mt-1">{t.subtitle}</p>
            </div>
            <button
              onClick={toggleLanguage}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-gray-100 hover:bg-gray-200 transition-colors"
              aria-label="Toggle language"
            >
              <Languages className="h-5 w-5 text-gray-700" />
              <span className="font-medium text-gray-700">
                {language === 'en' ? 'اردو' : 'English'}
              </span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-[calc(100vh-200px)]">
          {/* Chat Section */}
          <div className="h-full">
            <ChatInterface language={language} onTaskCreated={handleTaskCreated} />
          </div>

          {/* Tasks Section */}
          <div className="h-full flex flex-col bg-white rounded-lg shadow-sm border border-gray-200">
            {/* Tasks Header */}
            <div className="px-6 py-4 border-b border-gray-200">
              <div className="flex items-center justify-between mb-4">
                <h2 className={clsx('text-lg font-semibold text-gray-900', isRTL && 'text-right')}>
                  {t.tasks}
                </h2>
                <Filter className="h-5 w-5 text-gray-500" />
              </div>

              {/* Filter Tabs */}
              <div className="flex gap-2" dir={isRTL ? 'rtl' : 'ltr'}>
                {(['all', 'pending', 'completed'] as const).map((filterOption) => (
                  <button
                    key={filterOption}
                    onClick={() => setFilter(filterOption)}
                    className={clsx(
                      'px-4 py-2 rounded-lg text-sm font-medium transition-colors',
                      filter === filterOption
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    )}
                  >
                    {t[filterOption]}
                  </button>
                ))}
              </div>
            </div>

            {/* Tasks List */}
            <div className="flex-1 overflow-y-auto px-6 py-4">
              <TaskList
                tasks={tasks}
                loading={loading}
                error={error}
                onComplete={handleComplete}
                onDelete={handleDelete}
                language={language}
                filter={filter}
              />
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
