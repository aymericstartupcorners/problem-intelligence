'use client';

interface ConfidenceRingProps {
  score: number;
  color: string;
}

export default function ConfidenceRing({ score, color }: ConfidenceRingProps) {
  const circ = 2 * Math.PI * 15;
  const offset = circ - (score / 100) * circ;

  return (
    <div className="confidence-ring">
      <svg width="38" height="38" viewBox="0 0 38 38">
        <circle className="confidence-ring-bg" cx="19" cy="19" r="15" />
        <circle
          className="confidence-ring-fill"
          cx="19"
          cy="19"
          r="15"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          style={{ stroke: color }}
        />
      </svg>
      <span className="confidence-ring-text">{score}</span>
    </div>
  );
}
