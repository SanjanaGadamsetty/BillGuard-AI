/**
 * API Service - Handles all backend API calls
 * Base URL: http://localhost:8000
 */

import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

/**
 * Predict fraud for a single claim
 * @param {Object} claimData - Claim data object
 * @returns {Promise} - Prediction response
 */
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

export default {
  predictFraud,
  getDashboardStats,
  getProviderProfile
};
