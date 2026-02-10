'use client';

import { useState, useRef, useCallback, useEffect } from 'react';
import type { Problem } from '@/lib/types';

interface HoverPreviewProps {
  problems: Problem[];
}

export default function HoverPreview({ problems }: HoverPreviewProps) {
  const [visible, setVisible] = useState(false);
  const [idea, setIdea] = useState<Problem | null>(null);
  const [position, setPosition] = useState({ left: 0, top: 0 });
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const previewRef = useRef<HTMLDivElement>(null);

  const handleMouseEnter = useCallback((e: MouseEvent) => {
    const el = (e.currentTarget as HTMLElement);
    const ideaId = el.dataset.ideaId;
    if (!ideaId) return;

    timerRef.current = setTimeout(() => {
      const found = problems.find(p => p.id === ideaId);
      if (!found) return;
      setIdea(found);
      const rect = el.getBoundingClientRect();
      setPosition({
        left: Math.min(rect.left, window.innerWidth - 320),
        top: rect.top < 200 ? rect.bottom + 10 : rect.top - 10 - 160,
      });
      setVisible(true);
    }, 600);
  }, [problems]);

  const handleMouseLeave = useCallback(() => {
    if (timerRef.current) clearTimeout(timerRef.current);
    setVisible(false);
  }, []);

  useEffect(() => {
    if (window.innerWidth <= 900) return;

    const observer = new MutationObserver(() => {
      const elements = document.querySelectorAll<HTMLElement>('[data-idea-id]');
      elements.forEach(el => {
        el.removeEventListener('mouseenter', handleMouseEnter as EventListener);
        el.removeEventListener('mouseleave', handleMouseLeave);
        el.addEventListener('mouseenter', handleMouseEnter as EventListener);
        el.addEventListener('mouseleave', handleMouseLeave);
      });
    });

    const grid = document.getElementById('ideasGrid');
    if (grid) {
      observer.observe(grid, { childList: true, subtree: true });
    }

    // Initial bind
    document.querySelectorAll<HTMLElement>('[data-idea-id]').forEach(el => {
      el.addEventListener('mouseenter', handleMouseEnter as EventListener);
      el.addEventListener('mouseleave', handleMouseLeave);
    });

    return () => {
      observer.disconnect();
      document.querySelectorAll<HTMLElement>('[data-idea-id]').forEach(el => {
        el.removeEventListener('mouseenter', handleMouseEnter as EventListener);
        el.removeEventListener('mouseleave', handleMouseLeave);
      });
    };
  }, [handleMouseEnter, handleMouseLeave]);

  const tamStr = idea?.tam_value ? `$${(idea.tam_value / 1000000).toFixed(0)}M TAM` : '';

  return (
    <div
      ref={previewRef}
      className={`hover-preview ${visible ? 'visible' : ''}`}
      style={{ left: position.left, top: position.top }}
    >
      <h4>{idea?.title}</h4>
      <p>{((idea?.ai_summary || idea?.problem) || '').substring(0, 150)}&hellip;</p>
      <div className="hp-meta">
        {tamStr} &middot; {idea?.confidence_score}% validated
      </div>
    </div>
  );
}
