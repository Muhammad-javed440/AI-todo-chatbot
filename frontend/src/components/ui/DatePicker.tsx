import React from 'react';
import { Calendar, X } from 'lucide-react';
import clsx from 'clsx';

interface DatePickerProps {
  value?: string;
  onChange: (date: string | undefined) => void;
  label: string;
  language: 'en' | 'ur';
  minDate?: string;
}

export function DatePicker({ value, onChange, label, language, minDate }: DatePickerProps) {
  const isRTL = language === 'ur';
  const today = minDate || new Date().toISOString().split('T')[0];

  return (
    <div className={clsx('flex flex-col gap-2', isRTL && 'text-right')}>
      <label className="text-sm font-medium text-gray-700">{label}</label>
      <div className="flex gap-2">
        <div className="relative flex-1">
          <Calendar className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400 pointer-events-none" />
          <input
            type="date"
            value={value || ''}
            onChange={(e) => onChange(e.target.value || undefined)}
            min={today}
            className={clsx(
              'w-full pl-10 pr-3 py-2 rounded-lg border-2 border-gray-200',
              'focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent',
              'text-sm transition-all duration-200'
            )}
          />
        </div>
        {value && (
          <button
            onClick={() => onChange(undefined)}
            className="px-3 py-2 rounded-lg bg-gray-100 hover:bg-gray-200 transition-colors"
            aria-label="Clear date"
          >
            <X className="h-4 w-4 text-gray-600" />
          </button>
        )}
      </div>
    </div>
  );
}
