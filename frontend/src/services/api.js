import axios from 'axios';

const apiClient = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 10000,
});

export const predictFraud = async (claimData) => {
  const response = await apiClient.post('/api/v1/predict', claimData);
  return response.data;
};

export const getDashboardStats = async (period = 'today') => {
  const response = await apiClient.get('/api/v1/dashboard/stats', { params: { period } });
  return response.data;
};

export const getProviderProfile = async (npi) => {
  const response = await apiClient.get(`/api/v1/providers/${npi}/profile`);
  return response.data;
};
