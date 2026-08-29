import React from 'react';

interface Props {
  status: string;
  details: Record<string, any>;
}

export const VerificationResult: React.FC<Props> = ({ status, details }) => {
  return (
    <div className="card verification-card">
      <h3>Verification Status</h3>
      <div className={`status-badge status-${status ? status.toLowerCase() : 'pending'}`}>
        {status || 'PENDING'}
      </div>
      <div className="verification-details">
        <h4>Verification Checks:</h4>
        <ul>
          {details && Object.keys(details).length > 0 ? (
            Object.entries(details).map(([key, val]) => (
              <li key={key}>
                <strong>{key.replace('_', ' ')}:</strong> {String(val)}
              </li>
            ))
          ) : (
            <li>No details available</li>
          )}
        </ul>
      </div>
    </div>
  );
};
