import React from 'react';
import { AlertCircle, Circle } from 'lucide-react';
import clsx from 'clsx';

interface PriorityBadgeProps {
  priority: 'high' | 'medium' | 'low';
  language: 'en' | 'ur';
}

export function PriorityBadge({ priority, language }: PriorityBadgeProps) {
  const labels = {
    high: { en: 'High', ur: 'اعلیٰ' },
    medium: { en: 'Medium', ur: 'درمیانہ' },
    low: { en: 'Low', ur: 'کم' },
  };

  const colors = {
    high: 'bg-gradient-to-r from-red-100 to-pink-100 text-red-700 border-red-300',
    medium: 'bg-gradient-to-r from-yellow-100 to-amber-100 text-yellow-700 border-yellow-300',
    low: 'bg-gradient-to-r from-green-100 to-emerald-100 text-green-700 border-green-300',
  };

  const Icon = priority === 'high' ? AlertCircle : Circle;

  return (
    <span
      className={clsx(
        'inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-semibold border',
        colors[priority]
      )}
    >
      <Icon className="h-3 w-3" />
      {labels[priority][language]}
    </span>
  );
}
