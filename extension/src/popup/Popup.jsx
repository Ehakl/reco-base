import React, { useEffect, useState } from 'react';
import ReactDOM from 'react-dom/client';
import { checkHealth } from '../services/api';
import { getSessionId } from '../services/session';

function Popup() {
  const [isOnline, setIsOnline] = useState(false);
  const [sessionId, setSessionIdState] = useState(null);

  useEffect(() => {
    checkHealth().then(res => setIsOnline(res.success));
    getSessionId().then(id => setSessionIdState(id));
  }, []);

  const openPanel = () => {
    chrome.runtime.sendMessage({ type: 'TOGGLE_PANEL' });
    window.close();
  };

  return (
    <div className="popup-container">
      <div className="popup-header">
        <h1 className="popup-title">✨ RecoBase</h1>
        <div className="status-indicator">
          <div className={`status-dot ${isOnline ? 'online' : 'offline'}`}></div>
          {isOnline ? 'Online' : 'Offline'}
        </div>
      </div>
      
      <div className="popup-card">
        <p className="popup-session-info">
          {sessionId ? `Active Session: ${sessionId.substring(0, 8)}...` : 'No active session'}
        </p>
        <button className="popup-btn" onClick={openPanel}>
          Open Recommendations
        </button>
      </div>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById('popup-root')).render(<Popup />);
