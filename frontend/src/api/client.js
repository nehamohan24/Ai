/**
 * Centralized API client configuration
 * Uses environment variables for URL configuration
 * Supports both development and production environments
 */

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

/**
 * Fetch wrapper with error handling
 * @param {string} path - API endpoint path (e.g., "/analyze", "/query")
 * @param {object} options - Fetch options (method, body, headers, etc.)
 * @returns {Promise<object>} - Parsed JSON response
 * @throws {Error} - API errors or network issues
 */
export async function apiFetch(path, options = {}) {
  const url = `${API_URL}${path}`;
  
  const config = {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  };

  try {
    const res = await fetch(url, config);
    
    // Handle non-OK responses
    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));
      throw new Error(
        errorData.detail || 
        errorData.message || 
        `API error ${res.status}: ${res.statusText}`
      );
    }

    return await res.json();
  } catch (error) {
    console.error(`API request failed: ${url}`, error);
    throw error;
  }
}

/**
 * Upload files to the analyze endpoint
 * @param {File[]} files - Array of files to upload
 * @param {string} repoPath - Optional repo path
 * @returns {Promise<object>} - Analysis result
 */
export async function uploadFiles(files, repoPath = null) {
  const formData = new FormData();
  
  files.forEach(file => {
    formData.append("files", file);
  });
  
  if (repoPath) {
    formData.append("repo_path", repoPath);
  }

  // Use AbortController for timeout (120 seconds for analysis)
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 120000);

  try {
    const res = await fetch(`${API_URL}/analyze`, {
      method: "POST",
      body: formData,
      signal: controller.signal,
      // Note: Don't set Content-Type header, let browser set it with boundary
    });

    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));
      throw new Error(
        errorData.detail || 
        errorData.message || 
        `Upload failed: ${res.status}`
      );
    }

    return await res.json();
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new Error('Upload timeout: Analysis took longer than 2 minutes. Is your FastAPI server responsive?');
    }
    throw error;
  } finally {
    clearTimeout(timeoutId);
  }
}

/**
 * Query the RAG system
 * @param {string} question - Natural language question
 * @param {array} history - Conversation history
 * @returns {Promise<object>} - Query result
 */
export async function queryRAG(question, history = []) {
  return apiFetch("/query", {
    method: "POST",
    body: JSON.stringify({ question, history }),
  });
}

/**
 * Get knowledge graph
 * @returns {Promise<object>} - Graph data with nodes and edges
 */
export async function getKnowledgeGraph() {
  return apiFetch("/graph");
}

/**
 * Get drift analysis
 * @returns {Promise<object>} - Drift analysis data
 */
export async function getDriftAnalysis() {
  return apiFetch("/drift");
}

/**
 * Get audit log
 * @returns {Promise<object>} - Audit trail data
 */
export async function getAuditLog() {
  return apiFetch("/audit");
}

/**
 * Health check - verify backend is running
 * @returns {Promise<boolean>} - true if backend is healthy
 */
export async function healthCheck() {
  try {
    const res = await fetch(`${API_URL.replace("/api", "")}/`);
    return res.ok;
  } catch {
    return false;
  }
}

/**
 * Test analysis with sample files
 * @returns {Promise<object>} - Test analysis result
 */
export async function testAnalysis() {
  return apiFetch("/debug/test-files", {
    method: "POST",
  });
}

/**
 * Get debug info about uploads
 * @returns {Promise<object>} - Diagnostic information
 */
export async function getDebugInfo() {
  return apiFetch("/debug/upload-check");
}

/**
 * Check if all models are loaded
 * @returns {Promise<object>} - Model status
 */
export async function checkModels() {
  return apiFetch("/debug/models");
}

export default {
  apiFetch,
  uploadFiles,
  queryRAG,
  getKnowledgeGraph,
  getDriftAnalysis,
  getAuditLog,
  healthCheck,
  testAnalysis,
  getDebugInfo,
  checkModels,
  API_URL,
};
