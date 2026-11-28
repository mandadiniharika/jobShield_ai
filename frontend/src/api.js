import axios from 'axios';
const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000/api',
    withCredentials: true
});
export const getSampleCases=async()=> (await apiClient.get('/samples')).data;
export const analyzeOpportunity=async(payload)=> (await apiClient.post('/analyze',payload)).data;
export const getMe=async()=> (await apiClient.get('/auth/me')).data;
export const login=async(email,password)=> (await apiClient.post('/auth/login',{email,password})).data;
export const register=async(name,email,password)=> (await apiClient.post('/auth/register',{name,email,password})).data;
export const logout=async()=> (await apiClient.post('/auth/logout')).data;
export const getHistory=async()=> (await apiClient.get('/history')).data;
export const getAnalytics=async()=> (await apiClient.get('/analytics')).data;
export const getHistoryDetail=async(id)=> (await apiClient.get(`/history/${id}`)).data;
export const deleteHistory=async(id)=> (await apiClient.delete(`/history/${id}`)).data;
export const updateProfile=async(name)=> (await apiClient.patch('/profile',{name})).data;
export const changePassword=async(old_password,new_password)=> (await apiClient.post('/profile/password',{old_password,new_password})).data;
export default apiClient;
