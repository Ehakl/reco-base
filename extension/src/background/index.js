chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === 'TOGGLE_PANEL') {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]) {
        chrome.tabs.sendMessage(tabs[0].id, { type: 'TOGGLE_PANEL' }).catch(() => {});
      }
    });
    sendResponse({ success: true });
  } else if (message.type === 'GET_SESSION') {
    chrome.storage.session.get(['session_id'], (result) => {
      sendResponse({ session_id: result.session_id || null });
    });
    return true; // async response
  } else if (message.type === 'SET_SESSION') {
    chrome.storage.session.set({ session_id: message.session_id }, () => {
      sendResponse({ success: true });
    });
    return true; // async response
  }
});
