import React, { useState, useCallback } from 'react';
import {
  Typography,
  Box,
  Grid,
  TextField,
  Button,
  Paper,
  MenuItem,
  CircularProgress,
  Alert,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Card,
  CardContent,
  Divider
} from '@mui/material';
import { InfoOutlined } from '@mui/icons-material';
import { predictFraud } from '../services/api';

const getRiskColor = (riskLevel) => {
  switch (riskLevel) {
    case 'HIGH': return '#f44336';
    case 'MEDIUM': return '#ff9800';
    case 'LOW': return '#4caf50';
    default: return '#757575';
  }
};

const specialties = [
  'Family Practice',
  'Internal Medicine',
  'Cardiology',
  'Orthopedic Surgery',
  'General Surgery',
  'Pediatrics',
  'Dermatology',
  'Psychiatry'
];

const INITIAL_FORM = {
  claim_id: '',
  provider_npi: '',
  specialty: 'Family Practice',
  procedure_code: '',
  diagnosis_code: '',
  claim_amount: '',
  date_of_service: '',
  patient_id: '',
  patient_age: '',
  patient_gender: 'M'
};

function ClaimAnalysis() {
  const [formData, setFormData] = useState(INITIAL_FORM);

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [validationErrors, setValidationErrors] = useState({});

  const handleChange = useCallback((e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    setValidationErrors(prev => prev[name] ? { ...prev, [name]: null } : prev);
  }, []);

  const validateForm = useCallback(() => {
    const errors = {};

    // Required fields
    if (!formData.claim_id.trim()) {
      errors.claim_id = 'Claim ID is required';
    }

    // Provider NPI - must be 10 digits
    if (!formData.provider_npi.trim()) {
      errors.provider_npi = 'Provider NPI is required';
    } else if (!/^\d{10}$/.test(formData.provider_npi)) {
      errors.provider_npi = 'Provider NPI must be exactly 10 digits';
    }

    // Procedure code - must be 5 digits
    if (!formData.procedure_code.trim()) {
      errors.procedure_code = 'Procedure code is required';
    } else if (!/^\d{5}$/.test(formData.procedure_code)) {
      errors.procedure_code = 'Procedure code must be exactly 5 digits';
    }

    // Diagnosis code
    if (!formData.diagnosis_code.trim()) {
      errors.diagnosis_code = 'Diagnosis code is required';
    }

    // Claim amount - must be positive
    if (!formData.claim_amount) {
      errors.claim_amount = 'Claim amount is required';
    } else if (parseFloat(formData.claim_amount) <= 0) {
      errors.claim_amount = 'Claim amount must be greater than 0';
    }

    // Date of service
    if (!formData.date_of_service) {
      errors.date_of_service = 'Date of service is required';
    }

    // Patient ID
    if (!formData.patient_id.trim()) {
      errors.patient_id = 'Patient ID is required';
    }

    // Patient age - must be 0-120
    if (!formData.patient_age) {
      errors.patient_age = 'Patient age is required';
    } else {
      const age = parseInt(formData.patient_age);
      if (age < 0 || age > 120) {
        errors.patient_age = 'Patient age must be between 0 and 120';
      }
    }

    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  }, [formData]);

  const submitClaim = useCallback(async () => {
    setError(null);
    setLoading(true);
    try {
      const claimData = {
        ...formData,
        claim_amount: parseFloat(formData.claim_amount),
        patient_age: parseInt(formData.patient_age),
      };
      const prediction = await predictFraud(claimData);
      setResult(prediction);
    } catch (err) {
      if (!err.response) {
        if (err.code === 'ECONNABORTED') {
          setError('Request timed out after 10 seconds. The server may be overloaded — please try again.');
        } else {
          setError('Unable to connect to server. Please ensure the backend is running: python backend/main.py');
        }
      } else if (err.response.status === 422) {
        const errors = err.response.data?.errors;
        if (errors && errors.length > 0) {
          const messages = errors.map(e => `${e.field}: ${e.detail}`).join('; ');
          setError(`Invalid input — ${messages}`);
        } else {
          setError('Invalid input data. Please check all fields and try again.');
        }
      } else if (err.response.status === 503) {
        setError('ML models are not loaded. Please restart the backend server and wait for startup to complete.');
      } else if (err.response.status >= 500) {
        setError('Server error. Please try again or restart the backend server.');
      } else {
        const msg = err.response.data?.message || err.response.data?.detail;
        setError(typeof msg === 'string' ? msg : 'Failed to analyze claim. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  }, [formData]);

  const handleSubmit = useCallback((e) => {
    e.preventDefault();
    if (!validateForm()) return;
    submitClaim();
  }, [validateForm, submitClaim]);

  const handleRetry = useCallback(() => {
    submitClaim();
  }, [submitClaim]);

  const handleReset = useCallback(() => {
    setFormData(INITIAL_FORM);
    setResult(null);
    setError(null);
    setValidationErrors({});
  }, []);

  return (
    <Box sx={{ mt: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom sx={{ mb: 4 }}>
        Claim Analysis
      </Typography>

      <Grid container spacing={4}>
        {/* Left Side - Form */}
        <Grid item xs={12} md={6}>
          <Paper elevation={2} sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom sx={{ mb: 3 }}>
              Submit Claim for Analysis
            </Typography>

            <form onSubmit={handleSubmit}>
              <Grid container spacing={2}>
                {/* Claim ID */}
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Claim ID"
                    name="claim_id"
                    value={formData.claim_id}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.claim_id}
                    helperText={validationErrors.claim_id}
                    placeholder="e.g., CLM123456"
                  />
                </Grid>

                {/* Provider NPI */}
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Provider NPI"
                    name="provider_npi"
                    value={formData.provider_npi}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.provider_npi}
                    helperText={validationErrors.provider_npi || '10 digits'}
                    placeholder="e.g., 1234567890"
                    inputProps={{ maxLength: 10 }}
                  />
                </Grid>

                {/* Specialty */}
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    select
                    label="Specialty"
                    name="specialty"
                    value={formData.specialty}
                    onChange={handleChange}
                    required
                  >
                    {specialties.map((specialty) => (
                      <MenuItem key={specialty} value={specialty}>
                        {specialty}
                      </MenuItem>
                    ))}
                  </TextField>
                </Grid>

                {/* Procedure Code */}
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Procedure Code"
                    name="procedure_code"
                    value={formData.procedure_code}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.procedure_code}
                    helperText={validationErrors.procedure_code || 'CPT/E&M code (5 digits)'}
                    placeholder="e.g., 99213"
                    inputProps={{ maxLength: 5 }}
                  />
                </Grid>

                {/* Diagnosis Code */}
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Diagnosis Code"
                    name="diagnosis_code"
                    value={formData.diagnosis_code}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.diagnosis_code}
                    helperText={validationErrors.diagnosis_code || 'ICD-10 code'}
                    placeholder="e.g., E11.9"
                  />
                </Grid>

                {/* Claim Amount */}
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Claim Amount"
                    name="claim_amount"
                    type="number"
                    value={formData.claim_amount}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.claim_amount}
                    helperText={validationErrors.claim_amount}
                    placeholder="e.g., 185.50"
                    inputProps={{ min: 0, step: 0.01 }}
                    InputProps={{
                      startAdornment: <Typography sx={{ mr: 1 }}>$</Typography>
                    }}
                  />
                </Grid>

                {/* Date of Service */}
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Date of Service"
                    name="date_of_service"
                    type="date"
                    value={formData.date_of_service}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.date_of_service}
                    helperText={validationErrors.date_of_service}
                    InputLabelProps={{ shrink: true }}
                  />
                </Grid>

                {/* Patient ID */}
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Patient ID"
                    name="patient_id"
                    value={formData.patient_id}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.patient_id}
                    helperText={validationErrors.patient_id}
                    placeholder="e.g., PAT987654"
                  />
                </Grid>

                {/* Patient Age */}
                <Grid item xs={12} sm={3}>
                  <TextField
                    fullWidth
                    label="Patient Age"
                    name="patient_age"
                    type="number"
                    value={formData.patient_age}
                    onChange={handleChange}
                    required
                    error={!!validationErrors.patient_age}
                    helperText={validationErrors.patient_age}
                    placeholder="e.g., 45"
                    inputProps={{ min: 0, max: 120 }}
                  />
                </Grid>

                {/* Patient Gender */}
                <Grid item xs={12} sm={3}>
                  <TextField
                    fullWidth
                    select
                    label="Patient Gender"
                    name="patient_gender"
                    value={formData.patient_gender}
                    onChange={handleChange}
                    required
                  >
                    <MenuItem value="M">Male</MenuItem>
                    <MenuItem value="F">Female</MenuItem>
                  </TextField>
                </Grid>

                {/* Submit Button */}
                <Grid item xs={12}>
                  <Button
                    type="submit"
                    variant="contained"
                    color="primary"
                    fullWidth
                    size="large"
                    disabled={loading}
                    sx={{ mt: 2, py: 1.5 }}
                  >
                    {loading ? (
                      <>
                        <CircularProgress size={24} sx={{ mr: 1 }} color="inherit" />
                        Analyzing...
                      </>
                    ) : (
                      'Analyze Claim'
                    )}
                  </Button>
                </Grid>

                {/* Reset Button */}
                {(result || error) && (
                  <Grid item xs={12}>
                    <Button
                      variant="outlined"
                      fullWidth
                      onClick={handleReset}
                      disabled={loading}
                    >
                      Reset Form
                    </Button>
                  </Grid>
                )}
              </Grid>
            </form>
          </Paper>
        </Grid>

        {/* Right Side - Results */}
        <Grid item xs={12} md={6}>
          {error && (
            <Alert
              severity="error"
              sx={{ mb: 2 }}
              action={
                <Button
                  color="inherit"
                  size="small"
                  onClick={handleRetry}
                  disabled={loading}
                >
                  Retry
                </Button>
              }
            >
              {error}
            </Alert>
          )}

          {result ? (
            <Card elevation={2}>
              <CardContent>
                {/* Fraud Probability - Large Display */}
                <Box sx={{ textAlign: 'center', mb: 3 }}>
                  <Typography
                    variant="h3"
                    component="div"
                    fontWeight="bold"
                    sx={{ color: getRiskColor(result.risk_level) }}
                  >
                    {(result.fraud_probability * 100).toFixed(1)}%
                  </Typography>
                  <Typography variant="subtitle1" color="text.secondary">
                    Fraud Probability
                  </Typography>
                </Box>

                <Divider sx={{ mb: 3 }} />

                {/* Risk Level & Prediction Badges */}
                <Box sx={{ display: 'flex', gap: 1, justifyContent: 'center', mb: 3 }}>
                  <Chip
                    label={result.risk_level}
                    color={
                      result.risk_level === 'HIGH'
                        ? 'error'
                        : result.risk_level === 'MEDIUM'
                        ? 'warning'
                        : 'success'
                    }
                    sx={{ fontWeight: 'bold', fontSize: '0.9rem' }}
                  />
                  <Chip
                    label={result.prediction}
                    color={result.prediction === 'FRAUD' ? 'error' : 'success'}
                    variant="outlined"
                    sx={{ fontWeight: 'bold', fontSize: '0.9rem' }}
                  />
                </Box>

                {/* Confidence Score */}
                {result.confidence_score && (
                  <Box sx={{ mb: 3, textAlign: 'center' }}>
                    <Typography variant="body2" color="text.secondary">
                      Confidence Score: {(result.confidence_score * 100).toFixed(1)}%
                    </Typography>
                  </Box>
                )}

                <Divider sx={{ mb: 3 }} />

                {/* Explanation Section */}
                {result.explanation && result.explanation.length > 0 && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
                      Explanation
                    </Typography>
                    <List dense>
                      {result.explanation.map((item, index) => (
                        <ListItem key={index} sx={{ pl: 0 }}>
                          <ListItemIcon sx={{ minWidth: 36 }}>
                            <InfoOutlined color="primary" fontSize="small" />
                          </ListItemIcon>
                          <ListItemText
                            primary={item}
                            primaryTypographyProps={{
                              variant: 'body2',
                              sx: { lineHeight: 1.6 }
                            }}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </Box>
                )}

                {/* Detected Flags */}
                {result.flags && result.flags.length > 0 && (
                  <Box>
                    <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
                      Detected Flags
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                      {result.flags.map((flag, index) => (
                        <Chip
                          key={index}
                          label={flag.replace(/_/g, ' ')}
                          variant="outlined"
                          color="warning"
                          size="small"
                        />
                      ))}
                    </Box>
                  </Box>
                )}

                {/* Model Layer Predictions (Optional Debug Info) */}
                {result.layer_predictions && (
                  <Box sx={{ mt: 3, pt: 2, borderTop: '1px solid #e0e0e0' }}>
                    <Typography variant="caption" color="text.secondary" gutterBottom>
                      Model Predictions:
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 2, mt: 1, flexWrap: 'wrap' }}>
                      {result.layer_predictions.rules_engine !== undefined && (
                        <Typography variant="caption" color="text.secondary">
                          Rules: {result.layer_predictions.rules_engine ? 'FRAUD' : 'LEGIT'}
                        </Typography>
                      )}
                      {result.layer_predictions.isolation_forest !== undefined && (
                        <Typography variant="caption" color="text.secondary">
                          Isolation: {typeof result.layer_predictions.isolation_forest === 'number'
                            ? result.layer_predictions.isolation_forest.toFixed(2)
                            : result.layer_predictions.isolation_forest ? 'FRAUD' : 'LEGIT'}
                        </Typography>
                      )}
                      {result.layer_predictions.xgboost !== undefined && (
                        <Typography variant="caption" color="text.secondary">
                          XGBoost: {typeof result.layer_predictions.xgboost === 'number'
                            ? result.layer_predictions.xgboost.toFixed(2)
                            : result.layer_predictions.xgboost}
                        </Typography>
                      )}
                    </Box>
                  </Box>
                )}
              </CardContent>
            </Card>
          ) : (
            <Paper
              elevation={2}
              sx={{
                p: 3,
                height: '100%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: '#f5f5f5',
                minHeight: '400px'
              }}
            >
              <Typography variant="body1" color="text.secondary" align="center">
                Fill out the form and click "Analyze Claim" to see fraud detection results
              </Typography>
            </Paper>
          )}
        </Grid>
      </Grid>
    </Box>
  );
}

export default ClaimAnalysis;
