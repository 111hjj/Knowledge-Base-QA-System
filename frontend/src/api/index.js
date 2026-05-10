import axios from 'axios';

const getBaseURL = () => {
  const envBase = process.env?.VUE_APP_API_BASE_URL || '';

  if (envBase) {
    let baseURL = envBase;
    if (baseURL.startsWith(':')) {
      baseURL = `http://localhost${baseURL}`;
    }
    if (!baseURL.includes('/api')) {
      baseURL = baseURL.replace(/\/+$/, '') + '/api';
    }
    return baseURL;
  }

  return 'http://localhost:5000/api';
};

const apiClient = axios.create({
  baseURL: getBaseURL(),
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
});

apiClient.interceptors.response.use(
  response => response,
  error => {
    if (error.response) {
      console.error(`API Error ${error.response.status}:`, error.response.data);
    } else if (error.request) {
      console.error('Network Error:', error.message);
    } else {
      console.error('Request Error:', error.message);
    }
    return Promise.reject(error);
  }
);

export const api = {
  hello: () => apiClient.get('/hello'),
  testDb: () => apiClient.get('/test-db'),
  healthCheck: () => apiClient.get('/health-check'),
  getStats: () => apiClient.get('/stats'),

  uploadFile: (formData) => apiClient.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  uploadFiles: (formData) => apiClient.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  askQuestion: (data) => apiClient.post('/ask', data, { timeout: 120000 }),
  listKnowledgeFiles: () => apiClient.get('/knowledge-files'),
  getKnowledgeFiles: () => apiClient.get('/knowledge-files'),
  deleteKnowledgeFile: (fileId) => apiClient.delete(`/knowledge-files/${fileId}`),

  listConversations: (config) => apiClient.get('/conversations', config),
  getConversations: (config) => apiClient.get('/conversations', config),
  deleteConversation: (conversationId) => apiClient.delete(`/conversations/${conversationId}`),
  searchConversations: (query) => apiClient.get('/conversations/search', { params: { query } }),
  submitRating: (conversationId, rating) => apiClient.post(`/conversations/${conversationId}/rate`, { rating }),
  submitTextFeedback: (conversationId, feedback) => apiClient.post(`/conversations/${conversationId}/feedback`, { feedback_text: feedback }),
  semanticSearchConversations: (params) => apiClient.post('/conversations/semantic-search', params),

  saveRagConfig: (config) => apiClient.post('/rag-config', config),
  getRagConfig: () => apiClient.get('/rag-config')
};

export default apiClient;
