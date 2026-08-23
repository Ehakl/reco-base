import { API_BASE_URL, API_ENDPOINTS, REQUEST_TIMEOUT_MS, MAX_RETRIES, RETRY_DELAY_MS } from '../constants.js';

/**
 * Fetch wrapper with AbortController-based timeout.
 * Prevents requests from hanging indefinitely.
 */
async function fetchWithTimeout(url, options, timeoutMs) {
  const controller = new AbortController();
  const id = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(url, { ...options, signal: controller.signal });
    clearTimeout(id);
    return response;
  } catch (error) {
    clearTimeout(id);
    throw error;
  }
}

/**
 * Retry wrapper with exponential-ish delay.
 * Only retries on network errors, not on HTTP error responses.
 */
async function fetchWithRetry(url, options, retries, delay) {
  try {
    return await fetchWithTimeout(url, options, REQUEST_TIMEOUT_MS);
  } catch (error) {
    if (retries > 0) {
      await new Promise(resolve => setTimeout(resolve, delay));
      return fetchWithRetry(url, options, retries - 1, delay * 1.5);
    }
    throw error;
  }
}

/**
 * Parse API response, handling non-200 status codes and malformed JSON.
 * Always returns a structured { success, data, error } object.
 */
async function handleResponse(response) {
  try {
    const data = await response.json();
    if (!response.ok) {
      return { success: false, data: null, error: data.detail || `HTTP ${response.status}` };
    }
    return { success: true, data, error: null };
  } catch (err) {
    return { success: false, data: null, error: 'Malformed JSON response from server' };
  }
}

/**
 * POST /api/v1/extension/track
 * Sends the extracted page context to the backend for tracking.
 * The backend expects { session_id, page_context } as the request body.
 */
export async function trackPageContext(pageContext, sessionId) {
  try {
    const body = {
      session_id: sessionId || null,
      page_context: pageContext,
    };

    const response = await fetchWithRetry(`${API_BASE_URL}${API_ENDPOINTS.TRACK}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }, MAX_RETRIES, RETRY_DELAY_MS);

    return await handleResponse(response);
  } catch (error) {
    return { success: false, data: null, error: error.message || 'Network error' };
  }
}

/**
 * GET /api/v1/extension/recommend?session_id=...
 * Fetches recommendations for the current session.
 * session_id is passed as a query parameter.
 */
export async function getRecommendations(sessionId) {
  try {
    const url = `${API_BASE_URL}${API_ENDPOINTS.RECOMMEND}?session_id=${encodeURIComponent(sessionId)}`;

    const response = await fetchWithRetry(url, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },
    }, MAX_RETRIES, RETRY_DELAY_MS);

    return await handleResponse(response);
  } catch (error) {
    return { success: false, data: null, error: error.message || 'Network error' };
  }
}

/**
 * GET /health
 * Quick health check against the backend.
 * Uses a shorter timeout since this is a lightweight probe.
 */
export async function checkHealth() {
  try {
    const response = await fetchWithTimeout(
      `${API_BASE_URL}${API_ENDPOINTS.HEALTH}`,
      { method: 'GET' },
      5000
    );
    return { success: response.ok, error: null };
  } catch (error) {
    return { success: false, error: error.message || 'Backend unreachable' };
  }
}
