'use client';

import { useEffect, useRef, useCallback } from 'react';

interface HeroProps {
  problems: number;
  countries: number;
  industries: number;
}

export default function Hero({ problems, countries, industries }: HeroProps) {
  const problemsRef = useRef<HTMLDivElement>(null);
  const countriesRef = useRef<HTMLDivElement>(null);
  const industriesRef = useRef<HTMLDivElement>(null);
  const hasAnimated = useRef(false);

  const animateCounter = useCallback(
    (el: HTMLDivElement | null, target: number) => {
      if (!el) return;
      const duration = 900;
      const steps = 40;
      const increment = target / steps;
      let current = 0;

      const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
          el.textContent = String(target);
          clearInterval(timer);
        } else {
          el.textContent = String(Math.floor(current));
        }
      }, duration / steps);
    },
    []
  );

  useEffect(() => {
    if (hasAnimated.current) return;
    if (problems === 0 && countries === 0 && industries === 0) return;

    hasAnimated.current = true;
    animateCounter(problemsRef.current, problems);
    animateCounter(countriesRef.current, countries);
    animateCounter(industriesRef.current, industries);
  }, [problems, countries, industries, animateCounter]);

  return (
    <section className="hero" id="home">
      <div className="container">
        <div className="hero-grid">
          <div>
            <div className="hero-eyebrow">Evidence-Based Problem Discovery</div>
            <h1 className="hero-title">
              Find the problems
              <br />
              <em>worth solving</em>
            </h1>
            <p className="hero-desc">
              Real pain points from real communities — validated with evidence,
              TAM analysis, and willingness-to-pay signals. Build what people
              actually need.
            </p>
            <div className="hero-stats-row">
              <div className="hero-stat">
                <div className="hero-stat-num" ref={problemsRef}>
                  0
                </div>
                <div className="hero-stat-label">Problems</div>
              </div>
              <div className="hero-stat">
                <div className="hero-stat-num" ref={countriesRef}>
                  0
                </div>
                <div className="hero-stat-label">Countries</div>
              </div>
              <div className="hero-stat">
                <div className="hero-stat-num" ref={industriesRef}>
                  0
                </div>
                <div className="hero-stat-label">Industries</div>
              </div>
            </div>
          </div>
          <div className="hero-visual">
            <div className="hero-card-stack">
              <div className="hc-preview">
                <div className="hc-badge">
                  <i className="fas fa-fire"></i> Trending
                </div>
                <div className="hc-title">
                  Cross-border freelancer tax compliance
                </div>
                <div className="hc-text">
                  Digital nomads struggle with multi-jurisdiction tax
                  obligations...
                </div>
                <div className="hc-tags">
                  <span className="hc-tag">fintech</span>
                  <span className="hc-tag">tax</span>
                  <span className="hc-tag">remote-work</span>
                </div>
              </div>
              <div className="hc-preview">
                <div className="hc-badge">
                  <i className="fas fa-fire"></i> Trending
                </div>
                <div className="hc-title">
                  Local food delivery for rural areas
                </div>
                <div className="hc-text">
                  Small-town restaurants lack affordable delivery...
                </div>
              </div>
              <div className="hc-preview"></div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
