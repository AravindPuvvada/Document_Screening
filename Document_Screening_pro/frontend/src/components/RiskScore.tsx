import React from 'react';

interface Props {
  score: number;
}

export const RiskScore: React.FC<Props> = ({ score }) => {
  const getRiskLevel = (s: number) => {
    if (s < 30) return { label: 'Low Risk', color: '#10b981' };
    if (s < 70) return { label: 'Medium Risk', color: '#f59e0b' };
    return { label: 'High Risk / Fraud Suspected', color: '#ef4444' };
  };

  const risk = getRiskLevel(score || 0);

  return (
    <div className="card risk-card">
      <h3>Risk Analysis Score</h3>
      <div className="score-display" style={{ color: risk.color }}>
        <span className="score-value">{score || 0}%</span>
        <span className="score-label">{risk.label}</span>
      </div>
    </div>
  );
};
