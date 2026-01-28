import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add token to requests
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Handle auth errors
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// Authentication
export const authAPI = {
    login: (email, password) =>
        api.post('/api/auth/login', { email, password }),
    logout: () =>
        api.post('/api/auth/logout'),
    getCurrentUser: () =>
        api.get('/api/auth/me'),
};

// Containers
export const containersAPI = {
    list: (namespace = null) =>
        api.get('/api/containers', { params: { namespace } }),
    get: (name, namespace = 'default') =>
        api.get(`/api/containers/${name}`, { params: { namespace } }),
    deploy: (data) =>
        api.post('/api/containers/deploy', data),
    delete: (name, namespace = 'default') =>
        api.delete(`/api/containers/${name}`, { params: { namespace } }),
    isolate: (name, data) =>
        api.post(`/api/containers/${name}/isolate`, data),
};

// Alerts
export const alertsAPI = {
    list: (limit = 100, severity = null) =>
        api.get('/api/alerts', { params: { limit, severity } }),
    acknowledge: (alertId) =>
        api.post(`/api/alerts/${alertId}/acknowledge`),
};

// System
export const systemAPI = {
    getStatus: () =>
        api.get('/api/status'),
    getMetrics: () =>
        api.get('/api/metrics'),
};

// Demo
export const demoAPI = {
    createAlert: (rule, severity) =>
        api.post('/api/demo/create-alert', null, { params: { rule, severity } }),
};

export default api;
