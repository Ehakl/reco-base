import React, { useState, useEffect, useCallback } from 'react';
import PanelHeader from './PanelHeader';
import LoadingSkeleton from './LoadingSkeleton';
import ErrorState from './ErrorState';
import EmptyState from './EmptyState';
import RecoCard from './RecoCard';
import { extractPageContext } from '../../extractors';
import { trackPageContext, getRecommendations } from '../../services/api';
import { getSessionId, setSessionId } from '../../services/session';

/**
 * RecoPanel — Main recommendation panel component.
 * Implements a state machine: idle → loading → success | error | empty.
 *
 * Flow:
 * 1. Extract page context from DOM (4-layer extraction)
 * 2. POST context to /track (backend stores in Redis + FAISS)
 * 3. GET recommendations from /recommend
 * 4. Render recommendation cards or appropriate state
 */
export default function RecoPanel({ isOpen, onClose }) {
  const [state, setState] = useState('idle'); // idle | loading | success | error | empty
  const [data, setData] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);
  const [pageContext, setPageContext] = useState(null);

  const fetchRecommendations = useCallback(async () => {
    setState('loading');
    setErrorMsg(null);

    try {
      // Step 1: Extract context from current page DOM
      const context = extractPageContext();
      setPageContext(context);

      // Step 2: Get or initialize session ID
      let sessionId = await getSessionId();

      // Step 3: Track the page context on the backend
      const trackRes = await trackPageContext(context, sessionId);
      if (!trackRes.success) {
        throw new Error(trackRes.error || 'Failed to track page context');
      }

      // The backend generates/returns the session_id — use it going forward
      const serverSessionId = trackRes.data?.session_id;
      if (serverSessionId) {
        await setSessionId(serverSessionId);
        sessionId = serverSessionId;
      }

      // Step 4: Fetch recommendations
      const recoRes = await getRecommendations(sessionId);
      if (!recoRes.success) {
        throw new Error(recoRes.error || 'Failed to get recommendations');
      }

      // Step 5: Render based on result
      const recommendations = recoRes.data?.recommendations || [];
      if (recommendations.length > 0) {
        setData(recoRes.data);
        setState('success');
      } else {
        setState('empty');
      }
    } catch (err) {
      setErrorMsg(err.message || 'Something went wrong');
      setState('error');
    }
  }, []);

  // Trigger fetch when panel opens
  useEffect(() => {
    if (isOpen && state === 'idle') {
      fetchRecommendations();
    }
  }, [isOpen, state, fetchRecommendations]);

  // Reset state when panel closes so next open triggers a fresh fetch
  useEffect(() => {
    if (!isOpen && state !== 'idle') {
      setState('idle');
      setData(null);
      setErrorMsg(null);
    }
  }, [isOpen]);

  // Reset on URL change (SPA navigation)
  useEffect(() => {
    const handleUrlChange = () => {
      if (isOpen) {
        setState('idle');
      }
    };
    window.addEventListener('popstate', handleUrlChange);
    return () => window.removeEventListener('popstate', handleUrlChange);
  }, [isOpen]);

  return (
    <>
      <div className={`reco-overlay ${isOpen ? 'open' : ''}`} onClick={onClose} />
      <div className={`reco-panel ${isOpen ? 'open' : ''}`}>
        <PanelHeader
          onClose={onClose}
          pageTitle={pageContext?.title}
          source={data?.source}
        />
        <div className="reco-content">
          {state === 'loading' && <LoadingSkeleton />}
          {state === 'error' && (
            <ErrorState message={errorMsg} onRetry={fetchRecommendations} />
          )}
          {state === 'empty' && <EmptyState />}
          {state === 'success' && data?.recommendations?.map((reco, idx) => (
            <RecoCard key={idx} {...reco} />
          ))}
        </div>
      </div>
    </>
  );
}
