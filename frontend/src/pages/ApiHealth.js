import React, { useState, useEffect, useCallback } from 'react';
import {
  Box, Typography, Card, CardContent, Grid, Chip, Divider, Button,
} from '@mui/material';
import { Refresh, CheckCircle, Cancel } from '@mui/icons-material';
import { getModelsStatus } from '../services/api';

function ApiHealth() {
  const [health, setHealth] = useState(null);
  const [models, setModels] = useState(null);
  const [lastChecked, setLastChecked] = useState(null);
  const [checking, setChecking] = useState(false);
  const [responseTime, setResponseTime] = useState(null);

  const checkHealth = useCallback(async () => {
    setChecking(true);
    const start = Date.now();
    try {
      const [healthRes, modelsData] = await Promise.all([
        fetch('http://localhost:8000/health').then((r) => r.json()),
        getModelsStatus(),
      ]);
      setResponseTime(Date.now() - start);
      setHealth(healthRes);
      setModels(modelsData);
    } catch (err) {
      setHealth(null);
      setModels(null);
      setResponseTime(null);
    } finally {
      setLastChecked(new Date());
      setChecking(false);
    }
  }, []);

  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, [checkHealth]);

  const isOnline = health !== null;

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 3 }}>
        <Box>
          <Typography variant="h4" component="h1">API Health</Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Live backend status — auto-refreshes every 30 seconds
          </Typography>
        </Box>
        <Button startIcon={<Refresh />} onClick={checkHealth} variant="outlined" size="small" disabled={checking}>
          {checking ? 'Checking...' : 'Check Now'}
        </Button>
      </Box>

      {/* Overall Status */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Box
              sx={{
                width: 56,
                height: 56,
                borderRadius: '50%',
                bgcolor: isOnline ? '#f0f9f5' : '#fdecea',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              {isOnline ? (
                <CheckCircle sx={{ fontSize: 32, color: '#259B72' }} />
              ) : (
                <Cancel sx={{ fontSize: 32, color: '#DC5555' }} />
              )}
            </Box>
            <Box>
              <Typography variant="h5" fontWeight={700} color={isOnline ? 'success.main' : 'error.main'}>
                {checking ? 'Checking...' : isOnline ? 'API Online' : 'API Offline'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {lastChecked ? `Last checked: ${lastChecked.toLocaleTimeString()}` : 'Never checked'}
                {responseTime !== null && ` · Response: ${responseTime}ms`}
              </Typography>
            </Box>
            {isOnline && (
              <Box sx={{ ml: 'auto', display: 'flex', gap: 1 }}>
                <Chip
                  label={`v${health?.api_version || '1.0.0'}`}
                  size="small"
                  sx={{ bgcolor: '#EDF2F8', color: '#64748B' }}
                />
                <Chip
                  label={health?.status || 'unknown'}
                  size="small"
                  sx={{ bgcolor: '#f0f9f5', color: '#259B72', fontWeight: 700 }}
                />
              </Box>
            )}
          </Box>
        </CardContent>
      </Card>

      <Grid container spacing={2.5}>
        {/* Backend details */}
        <Grid item xs={12} md={6}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>Backend Info</Typography>
              <Divider sx={{ mb: 2 }} />
              {health ? (
                <>
                  {[
                    { label: 'Service', value: 'BillGuard AI FastAPI' },
                    { label: 'API Version', value: health.api_version || '1.0.0' },
                    { label: 'Status', value: health.status || '—' },
                    { label: 'Models Loaded', value: health.models_loaded ? 'Yes' : 'No' },
                    { label: 'Response Time', value: responseTime !== null ? `${responseTime}ms` : '—' },
                    { label: 'Base URL', value: 'http://localhost:8000' },
                  ].map((r) => (
                    <Box key={r.label} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1.5 }}>
                      <Typography variant="body2" color="text.secondary">{r.label}</Typography>
                      <Typography variant="body2" fontWeight={600}>{r.value}</Typography>
                    </Box>
                  ))}
                </>
              ) : (
                <Box sx={{ py: 3, textAlign: 'center' }}>
                  <Cancel sx={{ fontSize: 32, color: '#DC5555', mb: 1 }} />
                  <Typography variant="body2" color="text.secondary">
                    Backend unreachable. Please run: <code>python backend/main.py</code>
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Model status */}
        <Grid item xs={12} md={6}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>Model Status</Typography>
              <Divider sx={{ mb: 2 }} />
              {models ? (
                <>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1.5 }}>
                    <Typography variant="body2" color="text.secondary">Feature Count</Typography>
                    <Typography variant="body2" fontWeight={600}>{models.feature_count || '—'}</Typography>
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                    <Typography variant="body2" color="text.secondary">Provider Profiles</Typography>
                    <Typography variant="body2" fontWeight={600}>{models.provider_count || '—'}</Typography>
                  </Box>
                  <Divider sx={{ mb: 2 }} />
                  {Object.entries(models.models || {}).map(([key, status]) => (
                    <Box key={key} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1.5 }}>
                      <Typography variant="body2" color="text.secondary" sx={{ textTransform: 'capitalize' }}>
                        {key.replace(/_/g, ' ')}
                      </Typography>
                      <Chip
                        icon={
                          status === 'loaded' ? (
                            <CheckCircle sx={{ fontSize: '12px !important', color: '#259B72 !important' }} />
                          ) : (
                            <Cancel sx={{ fontSize: '12px !important', color: '#DC5555 !important' }} />
                          )
                        }
                        label={status}
                        size="small"
                        sx={{
                          bgcolor: status === 'loaded' ? '#f0f9f5' : '#fdecea',
                          color: status === 'loaded' ? '#259B72' : '#DC5555',
                          height: 20,
                          fontSize: '0.7rem',
                        }}
                      />
                    </Box>
                  ))}
                </>
              ) : (
                <Box sx={{ py: 3, textAlign: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    Model status unavailable.
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default ApiHealth;
