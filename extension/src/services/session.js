export async function getSessionId() {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage({ type: 'GET_SESSION' }, (response) => {
      resolve(response?.session_id || null);
    });
  });
}

export async function setSessionId(id) {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage({ type: 'SET_SESSION', session_id: id }, resolve);
  });
}

export async function clearSession() {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage({ type: 'SET_SESSION', session_id: null }, resolve);
  });
}
