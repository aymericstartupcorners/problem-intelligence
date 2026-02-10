'use client';

import { useState, useEffect, useCallback } from 'react';

const NAV_ITEMS = [
  { href: '#home', icon: 'fas fa-home', label: 'Home' },
  { href: '#ideas', icon: 'fas fa-lightbulb', label: 'Problems' },
  { href: '#analytics', icon: 'fas fa-chart-bar', label: 'Analytics' },
  { href: '#about', icon: 'fas fa-info-circle', label: 'About' },
];

export default function BottomNav() {
  const [activeLink, setActiveLink] = useState('#home');

  // Listen for nav-change events dispatched by Header
  useEffect(() => {
    function handleNavChange(e: Event) {
      const customEvent = e as CustomEvent<{ href: string }>;
      setActiveLink(customEvent.detail.href);
    }

    window.addEventListener('nav-change', handleNavChange);
    return () => {
      window.removeEventListener('nav-change', handleNavChange);
    };
  }, []);

  const handleNavClick = useCallback(
    (e: React.MouseEvent<HTMLAnchorElement>, href: string) => {
      e.preventDefault();
      setActiveLink(href);

      const targetId = href.substring(1);
      const target = document.getElementById(targetId);
      if (target) {
        target.scrollIntoView({ behavior: 'smooth' });
      }

      // Dispatch event so Header can sync
      window.dispatchEvent(
        new CustomEvent('nav-change', { detail: { href } })
      );
    },
    []
  );

  return (
    <nav className="bottom-nav">
      <div className="bottom-nav-items">
        {NAV_ITEMS.map((item) => (
          <a
            key={item.href}
            href={item.href}
            className={`bottom-nav-item${activeLink === item.href ? ' active' : ''}`}
            onClick={(e) => handleNavClick(e, item.href)}
          >
            <i className={item.icon}></i>
            {item.label}
          </a>
        ))}
      </div>
    </nav>
  );
}
