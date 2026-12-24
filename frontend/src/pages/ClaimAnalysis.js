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
  Divider,
  LinearProgress,
  Tooltip,
  Table,
  TableBody,
  TableRow,
  TableCell,
} from '@mui/material';
import {
  InfoOutlined,
  CheckCircle,
  Cancel,
  FlashOn,
  Lightbulb,
} from '@mui/icons-material';
import { predictFraud } from '../services/api';

const getRiskColor = (riskLevel) => {
  switch (riskLevel) {
    case 'HIGH': return '#DC5555';
    case 'MEDIUM': return '#E5A33B';
    case 'LOW': return '#259B72';
    default: return '#757575';
  }
};

const getRiskBg = (riskLevel) => {
  switch (riskLevel) {
    case 'HIGH': return '#fdf2f2';
    case 'MEDIUM': return '#fdf7ec';
    case 'LOW': return '#f0f9f5';
    default: return '#f5f5f5';
  }
};

const FLAG_INFO = {
  HIGH_EM_CODE: 'Highest-level E&M code (99215) billed — statistically associated with upcoding',
  AMOUNT_DEVIATION: 'Claim amount significantly above the specialty average',
  WEEKEND_SERVICE: 'Service billed on a weekend — common phantom billing indicator',
  HIGH_RISK_PROVIDER: 'Provider has a historical fraud rate above 10%',
  HIGH_99215_USAGE: 'Provider bills 99215 at an abnormally high rate vs peers',
  HIGH_VOLUME_PROVIDER: 'Provider claim volume is unusually high',
  HIGH_CODE_HIGH_AMOUNT: 'High E&M code combined with a high billed amount',
};

const specialties = [
  'Family Practice',
  'Internal Medicine',
  'Cardiology',
  'Orthopedic Surgery',
  'General Surgery',
  'Pediatrics',
  'Dermatology',
  'Psychiatry',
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
  patient_gender: 'M',
};

const DEMO_SCENARIOS = [
  {
    label: 'Legitimate',
    color: 'success',
    description: '99213 · $142 · Weekday · Expected: LOW risk',
    data: {
      claim_id: 'DEMO_LEGIT_001',
      provider_npi: '1026224160',
      specialty: 'Internal Medicine',
      procedure_code: '99213',
      diagnosis_code: 'Z00.00',
      claim_amount: '142',
      date_of_service: '2024-06-17',
      patient_id: 'PAT_DEMO_001',
      patient_age: '45',
      patient_gender: 'M',
    },
  },
  {
    label: 'Upcoding',
    color: 'error',
    description: '99215 · $245 · Weekday · Expected: HIGH risk',
    data: {
      claim_id: 'DEMO_FRAUD_002',
      provider_npi: '1063407935',
      specialty: 'Internal Medicine',
      procedure_code: '99215',
      diagnosis_code: 'J06.9',
      claim_amount: '245',
      date_of_service: '2024-06-17',
      patient_id: 'PAT_DEMO_002',
      patient_age: '62',
      patient_gender: 'F',
    },
  },
  {
    label: 'Phantom',
    color: 'warning',
    description: '99214 · $180 · Sunday · Expected: HIGH risk',
    data: {
      claim_id: 'DEMO_PHANTOM_003',
      provider_npi: '1063407935',
      specialty: 'Internal Medicine',
      procedure_code: '99214',
      diagnosis_code: 'M54.5',
      claim_amount: '180',
      date_of_service: '2024-06-16',
      patient_id: 'PAT_DEMO_003',
      patient_age: '38',
      patient_gender: 'F',
    },
  },
];

const SectionLabel = ({ label }) => (
  <Grid item xs={12}>
    <Typography
      variant="overline"
      color="text.secondary"
      sx={{ fontSize: '0.65rem', letterSpacing: '0.1em', fontWeight: 700 }}
    >
      {label}
    </Typography>
    <Divider sx={{ mt: 0.5 }} />
  </Grid>
);

function ClaimAnalysis() {
  const [formData, setFormData] = useState(INITIAL_FORM);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [validationErrors, setValidationErrors] = useState({});

  const handleChange = useCallback((e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    setValidationErrors((prev) => (prev[name] ? { ...prev, [name]: null } : prev));
  }, []);

  const loadDemo = useCallback((scenario) => {
    setFormData(scenario.data);
    setResult(null);
    setError(null);
    setValidationErrors({});
  }, []);

  const validateForm = useCallback(() => {
    const errors = {};
    if (!formData.claim_id.trim()) errors.claim_id = 'Required';
    if (!formData.provider_npi.trim()) {
      errors.provider_npi = 'Required';
    } else if (!/^\d{10}$/.test(formData.provider_npi)) {
      errors.provider_npi = 'Must be exactly 10 digits';
    }
    if (!formData.procedure_code.trim()) {
      errors.procedure_code = 'Required';
    } else if (!/^\d{5}$/.test(formData.procedure_code)) {
      errors.procedure_code = 'Must be exactly 5 digits';
    }
    if (!formData.diagnosis_code.trim()) errors.diagnosis_code = 'Required';
    if (!formData.claim_amount) {
      errors.claim_amount = 'Required';
    } else if (parseFloat(formData.claim_amount) <= 0) {
      errors.claim_amount = 'Must be > 0';
    }
    if (!formData.date_of_service) errors.date_of_service = 'Required';
    if (!formData.patient_id.trim()) errors.patient_id = 'Required';
    if (!formData.patient_age) {
      errors.patient_age = 'Required';
    } else {
      const age = parseInt(formData.patient_age);
      if (age < 0 || age > 120) errors.patient_age = 'Must be 0–120';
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
          setError('Request timed out after 10 seconds. Please try again.');
        } else {
          setError(
            'Unable to connect to server. Please ensure the backend is running: python backend/main.py'
          );
        }
      } else if (err.response.status === 422) {
        const errs = err.response.data?.errors;
        if (errs?.length) {
          setError(`Invalid input — ${errs.map((e) => `${e.field}: ${e.detail}`).join('; ')}`);
        } else {
          setError('Invalid input data. Please check all fields and try again.');
        }
      } else if (err.response.status === 503) {
        setError('ML models not loaded. Please restart the backend server.');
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

  const handleSubmit = useCallback(
    (e) => {
      e.preventDefault();
      if (!validateForm()) return;
      submitClaim();
    },
    [validateForm, submitClaim]
  );

  const handleRetry = useCallback(() => submitClaim(), [submitClaim]);

  const handleReset = useCallback(() => {
    setFormData(INITIAL_FORM);
    setResult(null);
    setError(null);
    setValidationErrors({});
  }, []);

  const probPercent = result ? (result.fraud_probability * 100).toFixed(1) : '0';

  return (
    <Box>
      {/* Page Header */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" component="h1">
          Claim Analysis
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
          Submit a healthcare claim to detect potential fraud using the 3-layer ML ensemble.
        </Typography>
      </Box>

      {/* Demo Scenarios */}
      <Paper
        elevation={0}
        sx={{ p: 2, mb: 3, bgcolor: '#EDF2F8', border: '1px solid #E5EAF1' }}
      >
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flexWrap: 'wrap' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <FlashOn sx={{ fontSize: 18, color: 'primary.main' }} />
            <Typography variant="subtitle2" color="primary">
              Quick Demo:
            </Typography>
          </Box>
          {DEMO_SCENARIOS.map((s) => (
            <Tooltip key={s.label} title={s.description} placement="top">
              <Button
                variant="outlined"
                color={s.color}
                size="small"
                onClick={() => loadDemo(s)}
              >
                {s.label}
              </Button>
            </Tooltip>
          ))}
          <Typography variant="caption" color="text.secondary" sx={{ ml: 'auto' }}>
            Click to pre-fill the form
          </Typography>
        </Box>
      </Paper>

      <Grid container spacing={3}>
        {/* Left — Form */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Claim Details
              </Typography>

              <form onSubmit={handleSubmit}>
                <Grid container spacing={2}>
                  {/* Provider Info */}
                  <SectionLabel label="Provider Info" />

                  <Grid item xs={12} sm={6}>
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

                  <Grid item xs={12}>
                    <TextField
                      fullWidth
                      select
                      label="Specialty"
                      name="specialty"
                      value={formData.specialty}
                      onChange={handleChange}
                      required
                    >
                      {specialties.map((s) => (
                        <MenuItem key={s} value={s}>
                          {s}
                        </MenuItem>
                      ))}
                    </TextField>
                  </Grid>

                  {/* Patient Info */}
                  <SectionLabel label="Patient Info" />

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

                  <Grid item xs={12} sm={3}>
                    <TextField
                      fullWidth
                      label="Age"
                      name="patient_age"
                      type="number"
                      value={formData.patient_age}
                      onChange={handleChange}
                      required
                      error={!!validationErrors.patient_age}
                      helperText={validationErrors.patient_age || '0–120'}
                      inputProps={{ min: 0, max: 120 }}
                    />
                  </Grid>

                  <Grid item xs={12} sm={3}>
                    <TextField
                      fullWidth
                      select
                      label="Gender"
                      name="patient_gender"
                      value={formData.patient_gender}
                      onChange={handleChange}
                      required
                    >
                      <MenuItem value="M">Male</MenuItem>
                      <MenuItem value="F">Female</MenuItem>
                    </TextField>
                  </Grid>

                  {/* Procedure & Billing */}
                  <SectionLabel label="Procedure & Billing" />

                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Procedure Code"
                      name="procedure_code"
                      value={formData.procedure_code}
                      onChange={handleChange}
                      required
                      error={!!validationErrors.procedure_code}
                      helperText={validationErrors.procedure_code || 'CPT/E&M (5 digits)'}
                      placeholder="e.g., 99213"
                      inputProps={{ maxLength: 5 }}
                    />
                  </Grid>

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
                      placeholder="185.50"
                      inputProps={{ min: 0, step: 0.01 }}
                      InputProps={{
                        startAdornment: (
                          <Typography sx={{ mr: 0.5, color: 'text.secondary' }}>$</Typography>
                        ),
                      }}
                    />
                  </Grid>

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

                  <Grid item xs={12}>
                    <Button
                      type="submit"
                      variant="contained"
                      color="primary"
                      fullWidth
                      size="large"
                      disabled={loading}
                      sx={{ mt: 1, py: 1.5, fontWeight: 700 }}
                    >
                      {loading ? (
                        <>
                          <CircularProgress size={20} sx={{ mr: 1 }} color="inherit" />
                          Analyzing Claim…
                        </>
                      ) : (
                        'Analyze Claim'
                      )}
                    </Button>
                  </Grid>

                  {(result || error) && (
                    <Grid item xs={12}>
                      <Button variant="outlined" fullWidth onClick={handleReset} disabled={loading}>
                        Reset Form
                      </Button>
                    </Grid>
                  )}
                </Grid>
              </form>
            </CardContent>
          </Card>
        </Grid>

        {/* Right — Results */}
        <Grid item xs={12} md={6}>
          {error && (
            <Alert
              severity="error"
              sx={{ mb: 2 }}
              action={
                <Button color="inherit" size="small" onClick={handleRetry} disabled={loading}>
                  Retry
                </Button>
              }
            >
              {error}
            </Alert>
          )}

          {result ? (
            <Card elevation={3}>
              {/* Result banner */}
              <Box
                sx={{
                  px: 3,
                  py: 2,
                  backgroundColor: getRiskBg(result.risk_level),
                  borderBottom: `3px solid ${getRiskColor(result.risk_level)}`,
                  display: 'flex',
                  alignItems: 'center',
                  gap: 1.5,
                }}
              >
                {result.prediction === 'FRAUD' ? (
                  <Cancel sx={{ fontSize: 32, color: getRiskColor(result.risk_level) }} />
                ) : (
                  <CheckCircle sx={{ fontSize: 32, color: getRiskColor(result.risk_level) }} />
                )}
                <Box>
                  <Typography
                    variant="h5"
                    fontWeight={700}
                    sx={{ color: getRiskColor(result.risk_level) }}
                  >
                    {result.prediction}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    Claim ID: {result.claim_id}
                  </Typography>
                </Box>
                <Box sx={{ ml: 'auto' }}>
                  <Chip
                    label={`${result.risk_level} RISK`}
                    sx={{
                      backgroundColor: getRiskColor(result.risk_level),
                      color: '#fff',
                      fontWeight: 700,
                    }}
                  />
                </Box>
              </Box>

              <CardContent>
                {/* Probability gauge */}
                <Box sx={{ mb: 2.5 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                    <Typography variant="subtitle2" fontWeight={700}>
                      Fraud Probability
                    </Typography>
                    <Typography
                      variant="h5"
                      fontWeight={700}
                      sx={{ color: getRiskColor(result.risk_level) }}
                    >
                      {probPercent}%
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={result.fraud_probability * 100}
                    sx={{
                      height: 12,
                      borderRadius: 6,
                      backgroundColor: '#E5EAF1',
                      '& .MuiLinearProgress-bar': {
                        backgroundColor: getRiskColor(result.risk_level),
                        borderRadius: 6,
                      },
                    }}
                  />
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 0.5 }}>
                    <Typography variant="caption" color="text.secondary">
                      0% (Legitimate)
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      Confidence: {(result.confidence_score * 100).toFixed(0)}%
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      100% (Fraud)
                    </Typography>
                  </Box>
                </Box>

                <Divider sx={{ mb: 2 }} />

                {/* Explanation */}
                {result.explanation?.length > 0 && (
                  <Box sx={{ mb: 2 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5, mb: 1 }}>
                      <Lightbulb sx={{ fontSize: 18, color: 'warning.main' }} />
                      <Typography variant="subtitle2" fontWeight={700}>
                        Why this prediction?
                      </Typography>
                    </Box>
                    <List dense disablePadding>
                      {result.explanation.map((item, i) => (
                        <ListItem key={i} sx={{ pl: 0, py: 0.5 }}>
                          <ListItemIcon sx={{ minWidth: 32 }}>
                            <InfoOutlined color="primary" sx={{ fontSize: 18 }} />
                          </ListItemIcon>
                          <ListItemText
                            primary={item}
                            primaryTypographyProps={{ variant: 'body2', sx: { lineHeight: 1.6 } }}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </Box>
                )}

                {/* Flags */}
                {result.flags?.length > 0 && (
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" fontWeight={700} sx={{ mb: 1 }}>
                      Risk Flags Detected
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 0.75, flexWrap: 'wrap' }}>
                      {result.flags.map((flag, i) => (
                        <Tooltip key={i} title={FLAG_INFO[flag] || flag} placement="top" arrow>
                          <Chip
                            label={flag.replace(/_/g, ' ')}
                            color="warning"
                            size="small"
                            sx={{ cursor: 'help' }}
                          />
                        </Tooltip>
                      ))}
                    </Box>
                    <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
                      Hover over a flag for details
                    </Typography>
                  </Box>
                )}

                {/* Model layer breakdown */}
                {result.layer_predictions && (
                  <>
                    <Divider sx={{ mb: 2 }} />
                    <Typography variant="subtitle2" fontWeight={700} sx={{ mb: 1 }}>
                      Model Layer Breakdown
                    </Typography>
                    <Table size="small">
                      <TableBody>
                        <TableRow>
                          <TableCell sx={{ border: 0, pl: 0, py: 0.5 }}>
                            <Typography variant="caption" color="text.secondary">Rules Engine</Typography>
                          </TableCell>
                          <TableCell sx={{ border: 0, py: 0.5 }}>
                            <Chip
                              label={result.layer_predictions.rules_engine ? 'FRAUD' : 'LEGIT'}
                              size="small"
                              color={result.layer_predictions.rules_engine ? 'error' : 'success'}
                              variant="outlined"
                            />
                          </TableCell>
                          <TableCell sx={{ border: 0, py: 0.5 }}>
                            <Typography variant="caption" color="text.secondary">Weight 20%</Typography>
                          </TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell sx={{ border: 0, pl: 0, py: 0.5 }}>
                            <Typography variant="caption" color="text.secondary">Isolation Forest</Typography>
                          </TableCell>
                          <TableCell sx={{ border: 0, py: 0.5 }}>
                            <Chip
                              label={result.layer_predictions.isolation_forest === 'N/A' ? 'N/A' : String(result.layer_predictions.isolation_forest)}
                              size="small"
                              variant="outlined"
                            />
                          </TableCell>
                          <TableCell sx={{ border: 0, py: 0.5 }}>
                            <Typography variant="caption" color="text.secondary">Weight 20%</Typography>
                          </TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell sx={{ border: 0, pl: 0, py: 0.5 }}>
                            <Typography variant="caption" color="text.secondary">XGBoost</Typography>
                          </TableCell>
                          <TableCell sx={{ border: 0, py: 0.5 }}>
                            <Chip
                              label={
                                typeof result.layer_predictions.xgboost === 'number'
                                  ? `${(result.layer_predictions.xgboost * 100).toFixed(0)}%`
                                  : String(result.layer_predictions.xgboost)
                              }
                              size="small"
                              color={
                                typeof result.layer_predictions.xgboost === 'number' &&
                                result.layer_predictions.xgboost > 0.5
                                  ? 'error'
                                  : 'success'
                              }
                              variant="outlined"
                            />
                          </TableCell>
                          <TableCell sx={{ border: 0, py: 0.5 }}>
                            <Typography variant="caption" color="text.secondary">Weight 60%</Typography>
                          </TableCell>
                        </TableRow>
                      </TableBody>
                    </Table>
                  </>
                )}
              </CardContent>
            </Card>
          ) : (
            <Paper
              elevation={0}
              sx={{
                p: 4,
                height: '100%',
                minHeight: 400,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                bgcolor: '#EDF2F8',
                border: '2px dashed #E5EAF1',
              }}
            >
              <InfoOutlined sx={{ fontSize: 48, color: '#64748B', opacity: 0.5, mb: 2 }} />
              <Typography variant="h6" color="text.secondary" align="center" gutterBottom>
                No Results Yet
              </Typography>
              <Typography variant="body2" color="text.secondary" align="center">
                Fill in the claim details and click <strong>Analyze Claim</strong>, or use a{' '}
                <strong>Quick Demo</strong> button above.
              </Typography>
            </Paper>
          )}
        </Grid>
      </Grid>
    </Box>
  );
}

export default ClaimAnalysis;
