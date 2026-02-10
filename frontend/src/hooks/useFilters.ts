'use client';

import { useState, useMemo, useCallback } from 'react';
import type { Problem } from '@/lib/types';

export type SortOption = 'default' | 'tam-desc' | 'tam-asc' | 'confidence-desc' | 'confidence-asc' | 'cost-asc' | 'cost-desc' | 'mentions-desc';
export type TabOption = 'all' | 'shortlist';

interface FilterState {
  search: string;
  region: string;
  industry: string;
  cost: string;
  noCode: string;
  sort: SortOption;
  tab: TabOption;
}

export function useFilters(problems: Problem[], likedIdeas: Set<string>) {
  const [filters, setFilters] = useState<FilterState>({
    search: '',
    region: '',
    industry: '',
    cost: '',
    noCode: '',
    sort: 'default',
    tab: 'all',
  });
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 9;

  const setSearch = useCallback((v: string) => { setFilters(f => ({ ...f, search: v })); setCurrentPage(1); }, []);
  const setRegion = useCallback((v: string) => { setFilters(f => ({ ...f, region: v })); setCurrentPage(1); }, []);
  const setIndustry = useCallback((v: string) => { setFilters(f => ({ ...f, industry: v })); setCurrentPage(1); }, []);
  const setCost = useCallback((v: string) => { setFilters(f => ({ ...f, cost: v })); setCurrentPage(1); }, []);
  const setNoCode = useCallback((v: string) => { setFilters(f => ({ ...f, noCode: v })); setCurrentPage(1); }, []);
  const setSort = useCallback((v: SortOption) => { setFilters(f => ({ ...f, sort: v })); setCurrentPage(1); }, []);
  const setTab = useCallback((v: TabOption) => { setFilters(f => ({ ...f, tab: v })); setCurrentPage(1); }, []);

  const resetFilters = useCallback(() => {
    setFilters({ search: '', region: '', industry: '', cost: '', noCode: '', sort: 'default', tab: filters.tab });
    setCurrentPage(1);
  }, [filters.tab]);

  const regions = useMemo(() =>
    Array.from(new Set(problems.map(p => p.region))).sort(),
    [problems]
  );

  const industries = useMemo(() =>
    Array.from(new Set(problems.map(p => p.industry))).sort(),
    [problems]
  );

  const filteredIdeas = useMemo(() => {
    const search = filters.search.toLowerCase();
    let ideas = problems.filter(idea => {
      const s = !search || idea.title.toLowerCase().includes(search) || idea.problem.toLowerCase().includes(search) || idea.country.toLowerCase().includes(search) || (idea.description || '').toLowerCase().includes(search);
      const r = !filters.region || idea.region === filters.region;
      const i = !filters.industry || idea.industry === filters.industry;
      const c = !filters.cost || idea.estimated_cost <= parseInt(filters.cost);
      const n = !filters.noCode || (filters.noCode === 'true' && idea.no_code_feasible) || (filters.noCode === 'false' && !idea.no_code_feasible);
      return s && r && i && c && n;
    });

    if (filters.tab === 'shortlist') {
      ideas = ideas.filter(i => likedIdeas.has(i.id));
    }

    // Sort
    const sorted = [...ideas];
    switch (filters.sort) {
      case 'tam-desc': sorted.sort((a, b) => (b.tam_value || 0) - (a.tam_value || 0)); break;
      case 'tam-asc': sorted.sort((a, b) => (a.tam_value || 0) - (b.tam_value || 0)); break;
      case 'confidence-desc': sorted.sort((a, b) => b.confidence_score - a.confidence_score); break;
      case 'confidence-asc': sorted.sort((a, b) => a.confidence_score - b.confidence_score); break;
      case 'cost-asc': sorted.sort((a, b) => a.estimated_cost - b.estimated_cost); break;
      case 'cost-desc': sorted.sort((a, b) => b.estimated_cost - a.estimated_cost); break;
      case 'mentions-desc': sorted.sort((a, b) => (b.mention_count || 0) - (a.mention_count || 0)); break;
    }

    return sorted;
  }, [problems, filters, likedIdeas]);

  const totalPages = Math.ceil(filteredIdeas.length / itemsPerPage);
  const paginatedIdeas = filteredIdeas.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);

  return {
    filters,
    setSearch, setRegion, setIndustry, setCost, setNoCode, setSort, setTab,
    resetFilters,
    regions, industries,
    filteredIdeas,
    paginatedIdeas,
    currentPage, setCurrentPage, totalPages, itemsPerPage,
  };
}
