'use client';

import type { Problem } from '@/lib/types';
import IdeaCard from './IdeaCard';

interface IdeaGridProps {
  ideas: Problem[];
  totalCount: number;
  currentPage: number;
  totalPages: number;
  itemsPerPage: number;
  likedIdeas: Set<string>;
  dislikedIdeas: Set<string>;
  compareSet: Set<string>;
  compareMode: boolean;
  loading: boolean;
  onCardClick: (idea: Problem) => void;
  onLike: (id: string) => void;
  onDislike: (id: string) => void;
  onShare: (id: string) => void;
  onCompareToggle: (id: string) => void;
  onPageChange: (page: number) => void;
  onResetFilters: () => void;
}

export default function IdeaGrid({
  ideas, totalCount, currentPage, totalPages, itemsPerPage,
  likedIdeas, dislikedIdeas, compareSet, compareMode, loading,
  onCardClick, onLike, onDislike, onShare, onCompareToggle,
  onPageChange, onResetFilters,
}: IdeaGridProps) {
  const scrollToResults = () => {
    document.querySelector('.results-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  const start = (currentPage - 1) * itemsPerPage + 1;
  const end = Math.min(currentPage * itemsPerPage, totalCount);

  return (
    <section className="results-section">
      <div className="container">
        <div className="results-header">
          <h2 className="results-title">Validated Problems</h2>
          <span className="results-count">
            {totalCount} result{totalCount !== 1 ? 's' : ''}
          </span>
        </div>

        {loading && (
          <div className="loading-state">
            <i className="fas fa-spinner fa-spin" />
            <p>Loading validated problems&hellip;</p>
          </div>
        )}

        {!loading && ideas.length === 0 && (
          <div className="empty-state">
            <i className="fas fa-search" />
            <p>No problems found matching your criteria</p>
            <button className="btn-primary" onClick={onResetFilters}>
              <i className="fas fa-redo" /> Clear Filters
            </button>
          </div>
        )}

        {!loading && ideas.length > 0 && (
          <>
            <div id="ideasGrid" className={`ideas-grid ${compareMode ? 'compare-mode' : ''}`}>
              {ideas.map((idea, idx) => (
                <IdeaCard
                  key={idea.id}
                  idea={idea}
                  index={idx}
                  isLiked={likedIdeas.has(idea.id)}
                  isDisliked={dislikedIdeas.has(idea.id)}
                  isCompared={compareSet.has(idea.id)}
                  compareMode={compareMode}
                  onCardClick={onCardClick}
                  onLike={onLike}
                  onDislike={onDislike}
                  onShare={onShare}
                  onCompareToggle={onCompareToggle}
                />
              ))}
            </div>

            {totalPages > 1 && (
              <div className="pagination">
                <button
                  className="pg-btn"
                  disabled={currentPage === 1}
                  onClick={() => { onPageChange(currentPage - 1); scrollToResults(); }}
                >
                  <i className="fas fa-chevron-left" /> Prev
                </button>
                <div className="pg-info">
                  <span className="page">Page {currentPage} / {totalPages}</span>
                  <span className="items">{start}&ndash;{end} of {totalCount}</span>
                </div>
                <button
                  className="pg-btn"
                  disabled={currentPage === totalPages}
                  onClick={() => { onPageChange(currentPage + 1); scrollToResults(); }}
                >
                  Next <i className="fas fa-chevron-right" />
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </section>
  );
}
