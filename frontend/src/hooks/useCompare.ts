'use client';

import { useState, useCallback } from 'react';

export function useCompare() {
  const [compareMode, setCompareMode] = useState(false);
  const [compareSet, setCompareSet] = useState<Set<string>>(new Set());
  const [showCompareModal, setShowCompareModal] = useState(false);

  const toggleCompareMode = useCallback(() => {
    setCompareMode(prev => {
      if (prev) {
        setCompareSet(new Set());
      }
      return !prev;
    });
  }, []);

  const toggleCompare = useCallback((ideaId: string) => {
    setCompareSet(prev => {
      const next = new Set(prev);
      if (next.has(ideaId)) {
        next.delete(ideaId);
      } else if (next.size < 3) {
        next.add(ideaId);
      }
      return next;
    });
  }, []);

  const openComparison = useCallback(() => {
    if (compareSet.size >= 2) {
      setShowCompareModal(true);
    }
  }, [compareSet.size]);

  const closeComparison = useCallback(() => {
    setShowCompareModal(false);
  }, []);

  return {
    compareMode, toggleCompareMode,
    compareSet, toggleCompare,
    showCompareModal, openComparison, closeComparison,
  };
}
