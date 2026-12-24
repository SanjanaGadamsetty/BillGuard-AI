import React, { useState, useEffect, useCallback } from 'react';
import {
  Box, Typography, Card, CardContent, Grid, Chip, Divider, Alert,
  Table, TableBody, TableRow, TableCell,
} from '@mui/material';
import { getModelsStatus } from '../services/api';
import LoadingState from '../components/common/LoadingState';

const MODEL_CARDS = [
  {
    title: 'Rules Engine',
    weight: '20%',
    color: '#2878D0',
    key: 'feature_names',
    description:
      'Deterministic rule-based system with 6 domain-specific fraud indicators. Checks E&M code patterns, amount deviations, weekend billing, provider risk, and billing volume anomalies.',
    type: 'Deterministic',
  },
  {
    title: 'Isolation Forest',
    weight: '20%',
    color: '#16A6A0',
    key: 'isolation_forest',
    description:
      'Unsupervised anomaly detection model trained on 650+ provider profiles. Identifies statistical outliers without relying on labeled fraud examples.',
    type: 'Unsupervised',
  },
  {
    title: 'XGBoost Classifier',
    weight: '60%',
    color: '#DC5555',
    key: 'xgboost',
    description:
      'Gradient-boosted decision tree trained on synthetic healthcare claims with 4.5% fraud rate. Primary discriminator using all 27 engineered features.',
    type: 'Supervised',
  },
];

const FEATURE_GROUPS = [
  { group: 'Basic', features: ['claim_amount', 'patient_age'] },
  { group: 'E&M Code', features: ['is_99215', 'is_high_em_code', 'em_code_level', 'amount_per_em_level'] },
  { group: 'Temporal', features: ['day_of_week', 'is_weekend', 'month', 'days_since_service'] },
  {
    group: 'Provider',
    features: [
      'provider_volume', 'provider_fraud_rate', 'provider_avg_amount',
      'provider_99215_rate', 'provider_weekend_rate', 'provider_amount_std',
      'provider_avg_em_level', 'provider_patient_variety', 'amount_vs_provider_avg',
      'high_risk_provider',
    ],
  },
  { group: 'Specialty', features: ['specialty_avg_amount', 'specialty_fraud_rate', 'amount_vs_specialty_avg'] },
  { group: 'Patient', features: ['patient_gender_encoded', 'is_pediatric'] },
  { group: 'Interaction', features: ['high_code_high_amount', 'weekend_high_code'] },
  { group: 'Provider Extra', features: ['provider_volume_category', 'provider_risk_score', 'provider_specialty_mismatch'] },
];

const PERF_METRICS = [
  { label: 'AUC-ROC', value: '0.92–0.95' },
  { label: 'Precision', value: '82%' },
  { label: 'Recall', value: '78%' },
  { label: 'F1 Score', value: '0.80' },
  { label: 'Avg Inference', value: '~14ms' },
  { label: 'Training Claims', value: '~65,000' },
];

function ModelIntelligence() {
  const [modelsStatus, setModelsStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchStatus = useCallback(async () => {
    try {
      const data = await getModelsStatus();
      setModelsStatus(data);
    } catch (err) {
      setModelsStatus(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStatus();
  }, [fetchStatus]);

  return (
    <Box>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" component="h1">Model Intelligence</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
          3-layer ensemble architecture — training metrics, features, and live model status
        </Typography>
      </Box>

      {/* Architecture flow */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>Ensemble Architecture</Typography>
          <Box
            sx={{
              display: 'flex',
              alignItems: 'center',
              gap: 1,
              overflowX: 'auto',
              py: 2,
              flexWrap: 'wrap',
              rowGap: 1,
            }}
          >
            {[
              { label: 'Raw Claim', sub: '10 input fields', color: '#2878D0' },
              { label: 'Feature Engineering', sub: '27 features', color: '#16A6A0' },
              { label: 'Rules Engine', sub: '20% weight', color: '#2878D0' },
              { label: 'Isolation Forest', sub: '20% weight', color: '#16A6A0' },
              { label: 'XGBoost', sub: '60% weight', color: '#DC5555' },
              { label: 'Ensemble Score', sub: 'Weighted avg', color: '#E5A33B' },
              { label: 'Risk Classification', sub: 'HIGH / MED / LOW', color: '#259B72' },
            ].map((step, i, arr) => (
              <Box key={step.label} sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Box
                  sx={{
                    px: 1.5,
                    py: 0.75,
                    bgcolor: `${step.color}1a`,
                    border: `1px solid ${step.color}50`,
                    borderRadius: 1.5,
                    textAlign: 'center',
                    minWidth: 110,
                  }}
                >
                  <Typography variant="caption" fontWeight={700} sx={{ color: step.color, display: 'block' }}>
                    {step.label}
                  </Typography>
                  <Typography sx={{ fontSize: '0.65rem', color: '#64748B' }}>{step.sub}</Typography>
                </Box>
                {i < arr.length - 1 && (
                  <Typography color="text.secondary" sx={{ fontSize: '1.1rem' }}>→</Typography>
                )}
              </Box>
            ))}
          </Box>
        </CardContent>
      </Card>

      {/* Model Cards */}
      <Grid container spacing={2.5} sx={{ mb: 3 }}>
        {MODEL_CARDS.map((model) => {
          const statusKey = model.key;
          const modelLoaded = modelsStatus?.models?.[statusKey] === 'loaded';
          return (
            <Grid item xs={12} md={4} key={model.title}>
              <Card sx={{ height: '100%' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
                    <Typography variant="h6" sx={{ fontSize: '1rem' }}>{model.title}</Typography>
                    <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                      <Chip
                        label={model.weight}
                        size="small"
                        sx={{ bgcolor: `${model.color}1a`, color: model.color, fontWeight: 700 }}
                      />
                      {loading ? null : (
                        <Chip
                          label={modelLoaded ? 'Online' : 'Offline'}
                          size="small"
                          sx={{
                            bgcolor: modelLoaded ? '#f0f9f5' : '#fdecea',
                            color: modelLoaded ? '#259B72' : '#DC5555',
                            height: 20,
                            fontSize: '0.65rem',
                          }}
                        />
                      )}
                    </Box>
                  </Box>
                  <Chip
                    label={model.type}
                    size="small"
                    variant="outlined"
                    sx={{ mb: 1.5, fontSize: '0.7rem', color: 'text.secondary' }}
                  />
                  <Typography variant="body2" color="text.secondary" sx={{ lineHeight: 1.6 }}>
                    {model.description}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          );
        })}
      </Grid>

      {/* Performance Metrics */}
      <Grid container spacing={2.5} sx={{ mb: 3 }}>
        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>Performance Metrics</Typography>
              <Alert severity="info" sx={{ mb: 2, fontSize: '0.75rem' }}>
                Training set evaluation on synthetic data
              </Alert>
              <Table size="small">
                <TableBody>
                  {PERF_METRICS.map((m) => (
                    <TableRow key={m.label}>
                      <TableCell sx={{ border: 0, pl: 0 }}>
                        <Typography variant="caption" color="text.secondary">{m.label}</Typography>
                      </TableCell>
                      <TableCell sx={{ border: 0 }} align="right">
                        <Typography variant="body2" fontWeight={700}>{m.value}</Typography>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </Grid>

        {/* Model Status */}
        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>Live Model Status</Typography>
              {loading ? (
                <LoadingState />
              ) : modelsStatus ? (
                <Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1.5 }}>
                    <Typography variant="body2" color="text.secondary">Feature count</Typography>
                    <Typography variant="body2" fontWeight={700}>{modelsStatus.feature_count || 27}</Typography>
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                    <Typography variant="body2" color="text.secondary">Provider profiles</Typography>
                    <Typography variant="body2" fontWeight={700}>{modelsStatus.provider_count || '—'}</Typography>
                  </Box>
                  <Divider sx={{ mb: 2 }} />
                  {Object.entries(modelsStatus.models || {}).map(([key, status]) => (
                    <Box key={key} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="caption" color="text.secondary" sx={{ textTransform: 'capitalize' }}>
                        {key.replace(/_/g, ' ')}
                      </Typography>
                      <Chip
                        label={status}
                        size="small"
                        sx={{
                          bgcolor: status === 'loaded' ? '#f0f9f5' : '#fdecea',
                          color: status === 'loaded' ? '#259B72' : '#DC5555',
                          height: 18,
                          fontSize: '0.65rem',
                        }}
                      />
                    </Box>
                  ))}
                </Box>
              ) : (
                <Alert severity="warning" sx={{ fontSize: '0.75rem' }}>
                  Could not fetch model status. Backend may be offline.
                </Alert>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Feature Groups */}
        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>27-Feature Engineering</Typography>
              <Box sx={{ maxHeight: 300, overflowY: 'auto' }}>
                {FEATURE_GROUPS.map((g) => (
                  <Box key={g.group} sx={{ mb: 1.5 }}>
                    <Typography
                      variant="caption"
                      sx={{ color: '#64748B', fontWeight: 700, letterSpacing: '0.08em', textTransform: 'uppercase' }}
                    >
                      {g.group} ({g.features.length})
                    </Typography>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 0.5 }}>
                      {g.features.map((f) => (
                        <Chip
                          key={f}
                          label={f}
                          size="small"
                          variant="outlined"
                          sx={{ fontSize: '0.65rem', height: 20, color: '#142D4E' }}
                        />
                      ))}
                    </Box>
                  </Box>
                ))}
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default ModelIntelligence;
