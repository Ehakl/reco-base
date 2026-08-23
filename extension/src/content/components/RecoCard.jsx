import React from 'react';

export default function RecoCard({ title, description, price, currency, imageUrl, reason, url }) {
  const displayPrice = price ? `${currency === 'USD' ? '$' : currency ? currency + ' ' : ''}${price}` : null;

  return (
    <div className="reco-card">
      {imageUrl && (
        <div className="reco-card-img-wrapper">
          <img src={imageUrl} alt={title} className="reco-card-img" loading="lazy" />
        </div>
      )}
      <div className="reco-card-body">
        <h3 className="reco-card-title">{title}</h3>
        {displayPrice && <div className="reco-card-price">{displayPrice}</div>}
        <p className="reco-card-desc">{description}</p>
        {reason && (
          <div className="reco-card-reason">
            <strong>Why: </strong> {reason}
          </div>
        )}
        {url ? (
          <a href={url} target="_blank" rel="noopener noreferrer" className="reco-card-cta">
            View Details
          </a>
        ) : (
          <div className="reco-card-cta" style={{background: '#666'}}>Learn More</div>
        )}
      </div>
    </div>
  );
}
