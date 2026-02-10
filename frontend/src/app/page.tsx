'use client';

import { useState, useCallback, useMemo } from 'react';
import { useProblems } from '@/hooks/useProblems';
import { useFilters } from '@/hooks/useFilters';
import { useLikes } from '@/hooks/useLikes';
import { useCompare } from '@/hooks/useCompare';
import type { Problem } from '@/lib/types';

import Header from '@/components/Header';
import Hero from '@/components/Hero';
import FilterToolbar from '@/components/FilterToolbar';
import IdeaGrid from '@/components/IdeaGrid';
import IdeaModal from '@/components/IdeaModal';
import CompareModal from '@/components/CompareModal';
import HoverPreview from '@/components/HoverPreview';
import Analytics from '@/components/Analytics';
import About from '@/components/About';
import Footer from '@/components/Footer';
import BottomNav from '@/components/BottomNav';
import Toast from '@/components/Toast';

export default function Home() {
  const { problems, loading } = useProblems();
  const { likedIdeas, dislikedIdeas, toggleLike, toggleDislike } = useLikes();
  const {
    filters, setSearch, setRegion, setIndustry, setCost, setNoCode, setSort, setTab,
    resetFilters, regions, industries,
    filteredIdeas, paginatedIdeas,
    currentPage, setCurrentPage, totalPages, itemsPerPage,
  } = useFilters(problems, likedIdeas);
  const {
    compareMode, toggleCompareMode,
    compareSet, toggleCompare,
    showCompareModal, openComparison, closeComparison,
  } = useCompare();

  const [selectedIdea, setSelectedIdea] = useState<Problem | null>(null);
  const [toastMsg, setToastMsg] = useState('');
  const [toastVisible, setToastVisible] = useState(false);

  const showToast = useCallback((msg: string) => {
    setToastMsg(msg);
    setToastVisible(true);
    setTimeout(() => setToastVisible(false), 2500);
  }, []);

  const handleLike = useCallback((id: string) => {
    const wasLiked = likedIdeas.has(id);
    toggleLike(id);
    if (!wasLiked) showToast('Added to shortlist');
  }, [likedIdeas, toggleLike, showToast]);

  const handleShare = useCallback((ideaId: string) => {
    const idea = problems.find(i => i.id === ideaId);
    if (!idea) return;
    const text = idea.title + ' \u2014 ' + (idea.ai_summary || idea.problem).substring(0, 100) + '...';
    if (navigator.share) {
      navigator.share({ title: 'Problem Intelligence: ' + idea.title, text, url: window.location.href }).catch(() => {});
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(
        idea.title + '\n' + (idea.ai_summary || idea.problem) +
        '\n\nTAM: ' + (idea.tam_value ? '$' + (idea.tam_value / 1000000).toFixed(0) + 'M' : 'TBD') +
        ' | Validation: ' + idea.confidence_score + '%'
      );
      showToast('Copied to clipboard!');
    }
  }, [problems, showToast]);

  const compareIdeas = useMemo(() =>
    Array.from(compareSet).map(id => problems.find(p => p.id === id)).filter(Boolean) as Problem[],
    [compareSet, problems]
  );

  const stats = useMemo(() => ({
    total: problems.length,
    countries: new Set(problems.map(p => p.country)).size,
    industries: new Set(problems.map(p => p.industry)).size,
  }), [problems]);

  return (
    <>
      <Header />

      <Hero
        problems={stats.total}
        countries={stats.countries}
        industries={stats.industries}
      />

      <FilterToolbar
        filters={filters}
        regions={regions}
        industries={industries}
        shortlistCount={likedIdeas.size}
        compareMode={compareMode}
        compareCount={compareSet.size}
        onSearchChange={setSearch}
        onRegionChange={setRegion}
        onIndustryChange={setIndustry}
        onCostChange={setCost}
        onNoCodeChange={setNoCode}
        onSortChange={setSort}
        onTabChange={setTab}
        onReset={resetFilters}
        onToggleCompare={toggleCompareMode}
        onOpenComparison={openComparison}
      />

      <IdeaGrid
        ideas={paginatedIdeas}
        totalCount={filteredIdeas.length}
        currentPage={currentPage}
        totalPages={totalPages}
        itemsPerPage={itemsPerPage}
        likedIdeas={likedIdeas}
        dislikedIdeas={dislikedIdeas}
        compareSet={compareSet}
        compareMode={compareMode}
        loading={loading}
        onCardClick={setSelectedIdea}
        onLike={handleLike}
        onDislike={toggleDislike}
        onShare={handleShare}
        onCompareToggle={toggleCompare}
        onPageChange={setCurrentPage}
        onResetFilters={resetFilters}
      />

      <Analytics problems={problems} />

      <About />

      <IdeaModal idea={selectedIdea} onClose={() => setSelectedIdea(null)} />

      {showCompareModal && (
        <CompareModal ideas={compareIdeas} onClose={closeComparison} />
      )}

      <HoverPreview problems={problems} />

      <Toast message={toastMsg} visible={toastVisible} />

      <Footer />
      <BottomNav />
    </>
  );
}
