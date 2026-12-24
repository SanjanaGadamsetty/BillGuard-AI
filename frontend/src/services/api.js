/**
 * API Service - Handles all backend API calls
 * Base URL: http://localhost:8000
 */

import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

/**
 * Predict fraud for a single claim
 * @param {Object} claimData - Claim data object
 * @returns {Promise} - Prediction response
 */
export const predictFraud = async (claimData) => {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/v1/predict`, claimData);
    return response.data;
  } catch (error) {
    console.error('Error predicting fraud:', error);
    throw error;
  }
};

/**
 * Get dashboard statistics
 * @param {string} period - Time period (today, week, month)
 * @returns {Promise} - Dashboard stats
 */
export const getDashboardStats = async (period = 'today') => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/v1/dashboard/stats`, {
      params: { period }
    });
    return response.data;
  } catch (error) {
    console.error('Error fetching dashboard stats:', error);
    throw error;
  }
};

/**
 * Get provider risk profile
 * @param {string} npi - Provider NPI number
 * @returns {Promise} - Provider profile data
 */
export const getProviderProfile = async (npi) => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/v1/providers/${npi}/profile`);
    return response.data;
  } catch (error) {
    console.error('Error fetching provider profile:', error);
    throw error;
  }
};

const api = {
  predictFraud,
  getDashboardStats,
  getProviderProfile
};

export default api;
