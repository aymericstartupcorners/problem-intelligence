'use client';

import type { SortOption, TabOption } from '@/hooks/useFilters';

interface FilterToolbarProps {
  filters: {
    search: string;
    region: string;
    industry: string;
    cost: string;
    noCode: string;
    sort: SortOption;
    tab: TabOption;
  };
  regions: string[];
  industries: string[];
  shortlistCount: number;
  compareMode: boolean;
  compareCount: number;
  onSearchChange: (v: string) => void;
  onRegionChange: (v: string) => void;
  onIndustryChange: (v: string) => void;
  onCostChange: (v: string) => void;
  onNoCodeChange: (v: string) => void;
  onSortChange: (v: SortOption) => void;
  onTabChange: (v: TabOption) => void;
  onReset: () => void;
  onToggleCompare: () => void;
  onOpenComparison: () => void;
}

export default function FilterToolbar({
  filters, regions, industries, shortlistCount,
  compareMode, compareCount,
  onSearchChange, onRegionChange, onIndustryChange, onCostChange, onNoCodeChange,
  onSortChange, onTabChange, onReset, onToggleCompare, onOpenComparison,
}: FilterToolbarProps) {
  return (
    <section className="toolbar" id="ideas">
      <div className="container">
        <div className="toolbar-top">
          <div className="filter-search">
            <i className="fas fa-search" />
            <input
              type="text"
              placeholder="Search problems, countries, industries\u2026"
              value={filters.search}
              onChange={(e) => onSearchChange(e.target.value)}
            />
          </div>
          <div className="filter-wrap">
            <select value={filters.region} onChange={(e) => onRegionChange(e.target.value)}>
              <option value="">All Regions</option>
              {regions.map(r => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div className="filter-wrap">
            <select value={filters.industry} onChange={(e) => onIndustryChange(e.target.value)}>
              <option value="">All Industries</option>
              {industries.map(i => <option key={i} value={i}>{i}</option>)}
            </select>
          </div>
          <div className="filter-wrap">
            <select value={filters.cost} onChange={(e) => onCostChange(e.target.value)}>
              <option value="">Any Budget</option>
              <option value="30000">Under $30k</option>
              <option value="40000">Under $40k</option>
              <option value="50000">Under $50k</option>
              <option value="60000">Under $60k</option>
            </select>
          </div>
          <div className="filter-wrap">
            <select value={filters.noCode} onChange={(e) => onNoCodeChange(e.target.value)}>
              <option value="">No-Code?</option>
              <option value="true">Yes</option>
              <option value="false">No</option>
            </select>
          </div>
          <button className="filter-reset-btn" onClick={onReset}>
            <i className="fas fa-redo" /> Reset
          </button>
        </div>
        <div className="toolbar-bottom">
          <div className="view-tabs">
            <button
              className={`view-tab ${filters.tab === 'all' ? 'active' : ''}`}
              onClick={() => onTabChange('all')}
            >
              <i className="fas fa-th-large" /> All
            </button>
            <button
              className={`view-tab ${filters.tab === 'shortlist' ? 'active' : ''}`}
              onClick={() => onTabChange('shortlist')}
            >
              <i className="fas fa-heart" /> Shortlist{' '}
              <span className="tab-count">{shortlistCount}</span>
            </button>
          </div>
          <div className="sort-group">
            <span className="sort-label">Sort:</span>
            <select
              className="sort-select"
              value={filters.sort}
              onChange={(e) => onSortChange(e.target.value as SortOption)}
            >
              <option value="default">Default</option>
              <option value="tam-desc">TAM ↓</option>
              <option value="tam-asc">TAM ↑</option>
              <option value="confidence-desc">Validation ↓</option>
              <option value="confidence-asc">Validation ↑</option>
              <option value="cost-asc">Cost ↑</option>
              <option value="cost-desc">Cost ↓</option>
              <option value="mentions-desc">Mentions ↓</option>
            </select>
          </div>
          <div className="compare-bar">
            <button
              className={`compare-toggle ${compareMode ? 'active' : ''}`}
              onClick={onToggleCompare}
            >
              <i className="fas fa-columns" /> Compare{' '}
              <span className="count">{compareCount}</span>
            </button>
            <button
              className={`compare-go ${compareCount >= 2 ? 'visible' : ''}`}
              onClick={onOpenComparison}
            >
              <i className="fas fa-eye" /> View Comparison
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
