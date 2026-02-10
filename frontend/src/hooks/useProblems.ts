'use client';

import { useState, useEffect } from 'react';
import type { Problem } from '@/lib/types';

export function useProblems() {
  const [problems, setProblems] = useState<Problem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchProblems() {
      try {
        const r = await fetch('/api/business-ideas?limit=100');
        const j = await r.json();
        setProblems(j.data || []);
      } catch (e) {
        console.error('Error fetching problems:', e);
        setProblems([]);
      } finally {
        setLoading(false);
      }
    }
    fetchProblems();
  }, []);

  return { problems, loading };
}
