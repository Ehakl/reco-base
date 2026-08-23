import React, { useState, useEffect } from 'react';
import RecoPanel from './components/RecoPanel';

export default function App() {
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    const messageListener = (msg, sender, sendResponse) => {
      if (msg.type === 'TOGGLE_PANEL') {
        setIsOpen((prev) => !prev);
        sendResponse({ success: true });
      }
    };
    
    chrome.runtime.onMessage.addListener(messageListener);
    return () => chrome.runtime.onMessage.removeListener(messageListener);
  }, []);

  return <RecoPanel isOpen={isOpen} onClose={() => setIsOpen(false)} />;
}
