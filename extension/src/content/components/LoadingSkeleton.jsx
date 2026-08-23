import React from 'react';

export default function LoadingSkeleton() {
  return (
    <>
      {[1, 2, 3].map(i => (
        <div key={i} className="reco-card reco-skeleton">
          <div className="reco-sk-img"></div>
          <div className="reco-sk-body">
            <div className="reco-sk-line"></div>
            <div className="reco-sk-line short"></div>
            <div style={{height: '8px'}}></div>
            <div className="reco-sk-line"></div>
            <div className="reco-sk-line"></div>
            <div className="reco-sk-btn"></div>
          </div>
        </div>
      ))}
    </>
  );
}
