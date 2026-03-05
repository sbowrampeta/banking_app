import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (email, fullName, password) =>
    api.post('/auth/register', { email, full_name: fullName, password }),
  login: (email, password) =>
    api.post('/auth/login', { email, password }),
  getCurrentUser: () =>
    api.get('/auth/me'),
};

export const accountsAPI = {
  createAccount: (accountType) =>
    api.post('/accounts/', { account_type: accountType }),
  listAccounts: () =>
    api.get('/accounts/'),
  getAccount: (accountId) =>
    api.get(`/accounts/${accountId}`),
  getBalance: (accountId) =>
    api.get(`/accounts/${accountId}/balance`),
};

export const transactionsAPI = {
  deposit: (accountId, amount, description) =>
    api.post(`/transactions/${accountId}/deposit`, { amount, description }),
  withdraw: (accountId, amount, description) =>
    api.post(`/transactions/${accountId}/withdraw`, { amount, description }),
  transfer: (accountId, toAccountId, amount, description) =>
    api.post(`/transactions/${accountId}/transfer`, {
      amount,
      to_account_id: toAccountId,
      description,
    }),
  getHistory: (accountId, limit = 50) =>
    api.get(`/transactions/${accountId}/history?limit=${limit}`),
  getLedger: (accountId, limit = 100) =>
    api.get(`/transactions/${accountId}/ledger?limit=${limit}`),
};

export default api;
