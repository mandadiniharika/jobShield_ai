
import axios from 'axios';

// Production backend URL
const API_URL =
    import.meta.env.VITE_API_URL ||
    'http://localhost:5000/api';

const apiClient = axios.create({
    baseURL: API_URL.replace(/\/+$/, ''),
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json'
    }
});

// Sample opportunities
export const getSampleCases = async () => {
    const response = await apiClient.get('/samples');
    return response.data;
};

// Verify opportunity
export const analyzeOpportunity = async (payload) => {
    const response = await apiClient.post('/analyze', payload);
    return response.data;
};

// Authentication
export const getMe = async () => {
    const response = await apiClient.get('/auth/me');
    return response.data;
};

export const login = async (email, password) => {
    const response = await apiClient.post('/auth/login', {
        email,
        password
    });
    return response.data;
};

export const register = async (name, email, password) => {
    const response = await apiClient.post('/auth/register', {
        name,
        email,
        password
    });
    return response.data;
};

export const logout = async () => {
    const response = await apiClient.post('/auth/logout');
    return response.data;
};

// History
export const getHistory = async () => {
    const response = await apiClient.get('/history');
    return response.data;
};

export const getHistoryDetail = async (id) => {
    const response = await apiClient.get(`/history/${id}`);
    return response.data;
};

export const deleteHistory = async (id) => {
    const response = await apiClient.delete(`/history/${id}`);
    return response.data;
};

// Analytics
export const getAnalytics = async () => {
    const response = await apiClient.get('/analytics');
    return response.data;
};

// Profile
export const updateProfile = async (name) => {
    const response = await apiClient.patch('/profile', { name });
    return response.data;
};

export const changePassword = async (old_password, new_password) => {
    const response = await apiClient.post('/profile/password', {
        old_password,
        new_password
    });
    return response.data;
};

export default apiClient;
