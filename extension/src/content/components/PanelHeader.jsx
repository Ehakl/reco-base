import React from 'react';

export default function PanelHeader({ onClose, pageTitle, source }) {
  return (
    <div className="reco-header">
      <div className="reco-header-content">
        <h2>
          ✨ RecoBase
          {source && <span className="reco-badge">{source}</span>}
        </h2>
        <p>{pageTitle || 'Analyzing page...'}</p>
      </div>
      <button className="reco-close" onClick={onClose} aria-label="Close panel">×</button>
    </div>
  );
}
