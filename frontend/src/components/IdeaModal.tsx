'use client';

import { useEffect } from 'react';
import type { Problem } from '@/lib/types';

interface IdeaModalProps {
  idea: Problem | null;
  onClose: () => void;
}

export default function IdeaModal({ idea, onClose }: IdeaModalProps) {
  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', handleKey);
    return () => document.removeEventListener('keydown', handleKey);
  }, [onClose]);

  useEffect(() => {
    if (idea) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'auto';
    }
    return () => { document.body.style.overflow = 'auto'; };
  }, [idea]);

  if (!idea) return null;

  const ev = idea.evidence_snippets || [];
  const wtp = idea.willingness_to_pay || [];
  const tamV = idea.tam_value ? '$' + (idea.tam_value / 1000000).toFixed(0) + 'M' : 'Not calculated';

  return (
    <div className="modal active" onClick={(e) => { if ((e.target as HTMLElement).classList.contains('modal')) onClose(); }}>
      <div className="modal-content">
        <button className="modal-close-btn" onClick={onClose}>&times;</button>
        <div className="modal-body">
          {/* Header */}
          <div className="modal-header">
            <h2 className="modal-title">{idea.title}</h2>
            <div className="modal-subtitle">
              <i className="fas fa-map-marker-alt" /> {idea.country} ({idea.region}) &middot; {idea.industry}
            </div>
            <div className="modal-badges">
              <span className="modal-badge confidence">
                <i className="fas fa-shield-alt" /> {idea.confidence_score}% Validated
              </span>
              <span className="modal-badge mentions">
                <i className="fas fa-comments" /> {idea.mention_count || 0} Mentions
              </span>
              <span className="modal-badge frequency">
                <i className="fas fa-chart-line" /> {idea.problem_frequency || 'Regular'}
              </span>
            </div>
          </div>

          {/* AI Summary */}
          {idea.ai_summary && (
            <div className="modal-section ai-summary-section">
              <h3 className="modal-section-title"><i className="fas fa-sparkles" /> AI Executive Summary</h3>
              <div className="modal-ai-summary">{idea.ai_summary}</div>
            </div>
          )}

          {/* Problem Statement */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-exclamation-triangle" /> Problem Statement</h3>
            <p>{idea.problem}</p>
            <div className="data-source-note">
              <i className="fas fa-database" /> <strong>Sources:</strong> {idea.data_source}
            </div>
          </div>

          {/* Evidence */}
          {ev.length > 0 && (
            <div className="modal-section evidence-section">
              <h3 className="modal-section-title"><i className="fas fa-quote-left" /> Evidence Snippets</h3>
              <div className="evidence-list">
                {ev.map((s, i) => (
                  <div key={i} className="evidence-item">
                    <i className="fas fa-user-circle" />
                    <p>&ldquo;{s}&rdquo;</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAM */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-chart-pie" /> TAM Analysis</h3>
            <div className="tam-highlight">
              <div className="tam-value">{tamV}</div>
              <div className="tam-label">Rough TAM Calculation</div>
            </div>
            <p className="tam-description">{idea.tam_analysis || 'Market analysis pending.'}</p>
          </div>

          {/* WTP */}
          {wtp.length > 0 && (
            <div className="modal-section">
              <h3 className="modal-section-title"><i className="fas fa-hand-holding-usd" /> Willingness-to-Pay</h3>
              <div className="wtp-signals">
                {wtp.map((s, i) => (
                  <div key={i} className="wtp-item">
                    <i className="fas fa-check-circle" />
                    <p>{s}</p>
                  </div>
                ))}
              </div>
              {idea.price_point && (
                <div className="price-point-box">
                  <i className="fas fa-tag" /> <strong>Price Point:</strong> {idea.price_point}
                </div>
              )}
            </div>
          )}

          {/* MVP Feasibility */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-rocket" /> MVP Feasibility</h3>
            <div className="feasibility-score">
              <div className="complexity-bar">
                <div className="complexity-label">Technical Complexity</div>
                <div className="complexity-meter">
                  <div className="complexity-fill" style={{ width: `${(idea.technical_complexity || 5) * 10}%` }} />
                </div>
                <div className="complexity-value">{idea.technical_complexity || 5}/10</div>
              </div>
            </div>
            <p className="feasibility-description">{idea.mvp_feasibility || 'Pending.'}</p>
            <div className="feasibility-meta">
              <div className="feasibility-item"><i className="fas fa-clock" /> <strong>Build:</strong> {idea.development_time}</div>
              <div className="feasibility-item"><i className="fas fa-users" /> <strong>Team:</strong> {idea.team_size}</div>
              <div className="feasibility-item"><i className="fas fa-code" /> <strong>No-Code:</strong> {idea.no_code_feasible ? 'Yes \u2705' : 'No \u274C'}</div>
            </div>
          </div>

          {/* Solution */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-lightbulb" /> Solution</h3>
            <p>{idea.description}</p>
          </div>

          {/* Tech Stack */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-code" /> Tech Stack</h3>
            <ul className="tech-list">
              {(idea.tech_stack || []).map((t, i) => (
                <li key={i} className="tech-item">{t}</li>
              ))}
            </ul>
          </div>

          {/* AI Tools */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-robot" /> AI Tools</h3>
            <ul>
              {(idea.ai_tools || []).map((t, i) => (
                <li key={i}>{t}</li>
              ))}
            </ul>
          </div>

          {/* Business Metrics */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-chart-bar" /> Business Metrics</h3>
            <div className="details-grid">
              <div className="detail-item"><div className="detail-label">MVP Cost</div><div className="detail-value">${idea.estimated_cost.toLocaleString()}</div></div>
              <div className="detail-item"><div className="detail-label">TAM</div><div className="detail-value">{tamV}</div></div>
              <div className="detail-item"><div className="detail-label">Market Size</div><div className="detail-value">{idea.market_size}</div></div>
              <div className="detail-item"><div className="detail-label">Frequency</div><div className="detail-value">{idea.problem_frequency || 'N/A'}</div></div>
              <div className="detail-item"><div className="detail-label">Validation</div><div className="detail-value">{idea.confidence_score}%</div></div>
              <div className="detail-item"><div className="detail-label">Complexity</div><div className="detail-value">{idea.technical_complexity || 5}/10</div></div>
            </div>
          </div>

          {/* Tags */}
          <div className="modal-section">
            <h3 className="modal-section-title"><i className="fas fa-tags" /> Tags</h3>
            <div className="idea-tags">
              {(idea.tags || []).map((t, i) => (
                <span key={i} className="tag">{t}</span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
