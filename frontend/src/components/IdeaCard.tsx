'use client';

import type { Problem } from '@/lib/types';
import { getIndustryColor } from '@/data/industry-colors';
import ConfidenceRing from './ConfidenceRing';

interface IdeaCardProps {
  idea: Problem;
  isLiked: boolean;
  isDisliked: boolean;
  isCompared: boolean;
  compareMode: boolean;
  onCardClick: (idea: Problem) => void;
  onLike: (id: string) => void;
  onDislike: (id: string) => void;
  onShare: (id: string) => void;
  onCompareToggle: (id: string) => void;
  index: number;
}

export default function IdeaCard({
  idea, isLiked, isDisliked, isCompared, compareMode,
  onCardClick, onLike, onDislike, onShare, onCompareToggle, index
}: IdeaCardProps) {
  const tam = idea.tam_value ? '$' + (idea.tam_value / 1000000).toFixed(0) + 'M' : 'TBD';
  const color = getIndustryColor(idea.industry);
  const tags = (idea.tags || []).slice(0, 3);

  const handleCardClick = () => {
    if (compareMode) {
      onCompareToggle(idea.id);
    } else {
      onCardClick(idea);
    }
  };

  return (
    <div
      className={`idea-card revealed ${isCompared ? 'compare-selected' : ''}`}
      data-idea-id={idea.id}
      style={{ '--accent-color': color, animationDelay: `${index * 60}ms` } as React.CSSProperties}
    >
      <div className="industry-accent" />
      <div
        className="compare-check"
        data-id={idea.id}
        onClick={(e) => { e.stopPropagation(); if (compareMode) onCompareToggle(idea.id); }}
      >
        <i className="fas fa-check" />
      </div>
      <div className="card-body" onClick={handleCardClick}>
        <div className="card-meta">
          <span className="card-location">
            <i className="fas fa-map-marker-alt" /> {idea.country}
          </span>
          <span className="card-tam">{tam} TAM</span>
        </div>
        <h3 className="card-title">{idea.title}</h3>
        <div className="card-ai">
          <div className="card-ai-label">
            <i className="fas fa-sparkles" /> AI Summary
          </div>
          <p className="card-ai-text">{idea.ai_summary || 'AI analysis in progress\u2026'}</p>
        </div>
        <div className="card-tags">
          {tags.map((t, i) => (
            <span key={i} className="card-tag">{t}</span>
          ))}
        </div>
        <div className="card-footer">
          <ConfidenceRing score={idea.confidence_score} color={color} />
          <div className="card-stats">
            <span className="card-stat">
              <i className="fas fa-comments" /> {idea.mention_count || 0}
            </span>
            <span className="card-stat">
              <i className="fas fa-dollar-sign" /> {(idea.estimated_cost / 1000).toFixed(0)}k
            </span>
          </div>
          <button
            className="card-share"
            title="Share"
            onClick={(e) => { e.stopPropagation(); onShare(idea.id); }}
          >
            <i className="fas fa-share-alt" />
          </button>
        </div>
      </div>
      <div className="card-actions">
        <button
          className={`action-btn like-btn ${isLiked ? 'active' : ''}`}
          onClick={(e) => { e.stopPropagation(); onLike(idea.id); }}
        >
          <i className="fas fa-thumbs-up" />
        </button>
        <button
          className={`action-btn dislike-btn ${isDisliked ? 'active' : ''}`}
          onClick={(e) => { e.stopPropagation(); onDislike(idea.id); }}
        >
          <i className="fas fa-thumbs-down" />
        </button>
      </div>
    </div>
  );
}
