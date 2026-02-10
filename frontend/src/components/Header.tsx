'use client';

import { useState, useCallback, useEffect } from 'react';

const NAV_ITEMS = [
  { href: '#home', label: 'Home' },
  { href: '#ideas', label: 'Problems' },
  { href: '#analytics', label: 'Analytics' },
  { href: '#about', label: 'About' },
];

export default function Header() {
  const [activeLink, setActiveLink] = useState('#home');

  // Listen for nav-change events dispatched by BottomNav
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

      // Dispatch a custom event so BottomNav can sync
      window.dispatchEvent(
        new CustomEvent('nav-change', { detail: { href } })
      );
    },
    []
  );

  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <a className="logo" href="#">
            <div className="logo-icon">Pi</div>
            <div className="logo-text">
              <span className="logo-title">Problem Intelligence</span>
              <span className="logo-sub">by StartupCorners</span>
            </div>
          </a>
          <nav className="nav-desktop">
            {NAV_ITEMS.map((item) => (
              <a
                key={item.href}
                href={item.href}
                className={`nav-link${activeLink === item.href ? ' active' : ''}`}
                onClick={(e) => handleNavClick(e, item.href)}
              >
                {item.label}
              </a>
            ))}
          </nav>
        </div>
      </div>
    </header>
  );
}
