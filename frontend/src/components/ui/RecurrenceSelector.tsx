import React from 'react';
import { Repeat } from 'lucide-react';
import clsx from 'clsx';
import { DatePicker } from './DatePicker';

interface RecurrenceConfig {
  frequency: 'daily' | 'weekly' | 'monthly';
  interval: number;
  endDate?: string;
}

interface RecurrenceSelectorProps {
  value?: RecurrenceConfig;
  onChange: (config: RecurrenceConfig | undefined) => void;
  language: 'en' | 'ur';
}

export function RecurrenceSelector({ value, onChange, language }: RecurrenceSelectorProps) {
  const isRTL = language === 'ur';

  const translations = {
    en: {
      repeat: 'Repeat',
      every: 'Every',
      days: 'days',
      weeks: 'weeks',
      months: 'months',
      until: 'Until (optional)',
      daily: 'Daily',
      weekly: 'Weekly',
      monthly: 'Monthly',
    },
    ur: {
      repeat: 'دوبارہ کریں',
      every: 'ہر',
      days: 'دن',
      weeks: 'ہفتے',
      months: 'مہینے',
      until: 'تک (اختیاری)',
      daily: 'روزانہ',
      weekly: 'ہفتہ وار',
      monthly: 'ماہانہ',
    },
  };

  const t = translations[language];

  const handleFrequencyChange = (frequency: 'daily' | 'weekly' | 'monthly') => {
    onChange({
      frequency,
      interval: value?.interval || 1,
      endDate: value?.endDate,
    });
  };

  const handleIntervalChange = (interval: number) => {
    if (value) {
      onChange({ ...value, interval });
    }
  };

  const handleEndDateChange = (endDate: string | undefined) => {
    if (value) {
      onChange({ ...value, endDate });
    }
  };

  return (
    <div className={clsx('space-y-3', isRTL && 'text-right')}>
      <div className="flex items-center gap-2">
        <Repeat className="h-4 w-4 text-indigo-600" />
        <span className="text-sm font-medium text-gray-700">{t.repeat}</span>
      </div>

      {/* Frequency Selector */}
      <div className="flex gap-2">
        {(['daily', 'weekly', 'monthly'] as const).map((freq) => (
          <button
            key={freq}
            onClick={() => handleFrequencyChange(freq)}
            className={clsx(
              'px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200',
              value?.frequency === freq
                ? 'bg-indigo-500 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            )}
          >
            {t[freq]}
          </button>
        ))}
      </div>

      {value && (
        <>
          {/* Interval Input */}
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-600">{t.every}</span>
            <input
              type="number"
              min="1"
              max="365"
              value={value.interval}
              onChange={(e) => handleIntervalChange(parseInt(e.target.value) || 1)}
              className="w-20 px-3 py-2 rounded-lg border-2 border-gray-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 text-sm text-center"
            />
            <span className="text-sm text-gray-600">
              {value.frequency === 'daily' ? t.days : value.frequency === 'weekly' ? t.weeks : t.months}
            </span>
          </div>

          {/* End Date */}
          <DatePicker
            value={value.endDate}
            onChange={handleEndDateChange}
            label={t.until}
            language={language}
          />
        </>
      )}
    </div>
  );
}
