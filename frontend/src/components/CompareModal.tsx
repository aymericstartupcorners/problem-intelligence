'use client';

import React, { useEffect } from 'react';
import type { Problem } from '@/lib/types';

interface CompareModalProps {
  ideas: Problem[];
  onClose: () => void;
}

const compareRows = [
  { label: 'Country', getValue: (i: Problem) => `${i.country} (${i.region})` },
  { label: 'Industry', getValue: (i: Problem) => i.industry },
  { label: 'TAM', getValue: (i: Problem) => i.tam_value ? `$${(i.tam_value / 1000000).toFixed(0)}M` : 'TBD' },
  { label: 'Validation', getValue: (i: Problem) => `${i.confidence_score}%` },
  { label: 'Mentions', getValue: (i: Problem) => `${i.mention_count || 0}` },
  { label: 'MVP Cost', getValue: (i: Problem) => `$${i.estimated_cost.toLocaleString()}` },
  { label: 'Build Time', getValue: (i: Problem) => i.development_time },
  { label: 'Team', getValue: (i: Problem) => `${i.team_size} people` },
  { label: 'No-Code', getValue: (i: Problem) => i.no_code_feasible ? 'Yes \u2705' : 'No \u274C' },
  { label: 'Complexity', getValue: (i: Problem) => `${i.technical_complexity || 5}/10` },
];

export default function CompareModal({ ideas, onClose }: CompareModalProps) {
  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', handleKey);
    document.body.style.overflow = 'hidden';
    return () => {
      document.removeEventListener('keydown', handleKey);
      document.body.style.overflow = 'auto';
    };
  }, [onClose]);

  if (ideas.length < 2) return null;

  return (
    <div className="compare-modal active" onClick={(e) => { if ((e.target as HTMLElement).classList.contains('compare-modal')) onClose(); }}>
      <div className="compare-content">
        <button className="compare-close" onClick={onClose}>&times;</button>
        <h2 className="compare-title">Side-by-Side Comparison</h2>
        <div className={`compare-grid cols-${ideas.length}`}>
          {/* Header row */}
          <div className="compare-cell label header" />
          {ideas.map(idea => (
            <div key={idea.id} className="compare-cell header">{idea.title}</div>
          ))}
          {/* Data rows */}
          {compareRows.map(row => (
            <React.Fragment key={row.label}>
              <div className="compare-cell label">{row.label}</div>
              {ideas.map(idea => (
                <div key={idea.id} className="compare-cell">{row.getValue(idea)}</div>
              ))}
            </React.Fragment>
          ))}
        </div>
      </div>
    </div>
  );
}
