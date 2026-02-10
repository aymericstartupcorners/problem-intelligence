'use client';

import { useState, useCallback } from 'react';

function loadSet(key: string): Set<string> {
  if (typeof window === 'undefined') return new Set();
  try {
    return new Set(JSON.parse(localStorage.getItem(key) || '[]'));
  } catch {
    return new Set();
  }
}

function saveSet(key: string, set: Set<string>) {
  localStorage.setItem(key, JSON.stringify(Array.from(set)));
}

export function useLikes() {
  const [likedIdeas, setLikedIdeas] = useState<Set<string>>(() => loadSet('likedIdeas'));
  const [dislikedIdeas, setDislikedIdeas] = useState<Set<string>>(() => loadSet('dislikedIdeas'));

  const toggleLike = useCallback((ideaId: string) => {
    setLikedIdeas(prev => {
      const next = new Set(prev);
      if (next.has(ideaId)) {
        next.delete(ideaId);
      } else {
        next.add(ideaId);
      }
      saveSet('likedIdeas', next);
      return next;
    });
    setDislikedIdeas(prev => {
      const next = new Set(prev);
      next.delete(ideaId);
      saveSet('dislikedIdeas', next);
      return next;
    });
    return !likedIdeas.has(ideaId); // returns true if we just liked it
  }, [likedIdeas]);

  const toggleDislike = useCallback((ideaId: string) => {
    setDislikedIdeas(prev => {
      const next = new Set(prev);
      if (next.has(ideaId)) {
        next.delete(ideaId);
      } else {
        next.add(ideaId);
      }
      saveSet('dislikedIdeas', next);
      return next;
    });
    setLikedIdeas(prev => {
      const next = new Set(prev);
      next.delete(ideaId);
      saveSet('likedIdeas', next);
      return next;
    });
  }, []);

  return { likedIdeas, dislikedIdeas, toggleLike, toggleDislike };
}
