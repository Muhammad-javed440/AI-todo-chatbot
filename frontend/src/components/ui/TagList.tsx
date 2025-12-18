import React from 'react';
import { X } from 'lucide-react';
import clsx from 'clsx';

interface TagListProps {
  tags: string[];
  language: 'en' | 'ur';
  onRemove?: (tag: string) => void;
  editable?: boolean;
}

export function TagList({ tags, language, onRemove, editable = false }: TagListProps) {
  const isRTL = language === 'ur';

  if (tags.length === 0) return null;

  return (
    <div className={clsx('flex flex-wrap gap-1.5', isRTL && 'flex-row-reverse')}>
      {tags.map((tag) => (
        <span
          key={tag}
          className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-medium bg-indigo-100 text-indigo-700 border border-indigo-200"
        >
          {tag}
          {editable && onRemove && (
            <button
              onClick={() => onRemove(tag)}
              className="hover:bg-indigo-200 rounded-full p-0.5 transition-colors"
              aria-label={`Remove tag ${tag}`}
            >
              <X className="h-3 w-3" />
            </button>
          )}
        </span>
      ))}
    </div>
  );
}
