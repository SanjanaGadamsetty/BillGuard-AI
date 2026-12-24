import React from 'react';
import {
  Box, Typography, Card, CardContent, Divider, Chip, Alert, Grid,
} from '@mui/material';
import { InfoOutlined } from '@mui/icons-material';

const CONFIG_ROWS = [
  { label: 'API Base URL', value: 'http://localhost:8000' },
  { label: 'Prediction Endpoint', value: '/api/v1/predict' },
  { label: 'Dashboard Endpoint', value: '/api/v1/dashboard/stats' },
  { label: 'Models Status', value: '/api/v1/models/status' },
  { label: 'API Timeout', value: '10,000 ms' },
];

const APP_INFO = [
  { label: 'App Version', value: '1.0.0' },
  { label: 'Model Version', value: 'BillGuard v1 (XGBoost + Isolation Forest)' },
  { label: 'Feature Pipeline', value: '27-feature engineering (v1)' },
  { label: 'Training Dataset', value: 'Synthetic healthcare claims (~65,000)' },
  { label: 'Fraud Rate (Training)', value: '4.5%' },
  { label: 'Team', value: 'Skewed & Confused — EXL × IIT Madras Shaastra 2027' },
];

function Settings() {
  return (
    <Box>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" component="h1">Settings</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
          Application configuration and system information
        </Typography>
      </Box>

      <Alert severity="info" sx={{ mb: 3 }} icon={<InfoOutlined />}>
        Settings are read-only in this version. Configuration changes require editing the source code.
      </Alert>

      <Grid container spacing={2.5}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">API Configuration</Typography>
                <Chip label="Read-only" size="small" sx={{ bgcolor: '#EDF2F8', color: '#64748B' }} />
              </Box>
              <Divider sx={{ mb: 2 }} />
              {CONFIG_ROWS.map((r) => (
                <Box key={r.label} sx={{ mb: 2 }}>
                  <Typography variant="caption" color="text.secondary" fontWeight={700}>
                    {r.label}
                  </Typography>
                  <Box
                    sx={{
                      mt: 0.5,
                      p: 1,
                      bgcolor: '#F5F8FC',
                      borderRadius: 1,
                      border: '1px solid #E5EAF1',
                      fontFamily: 'monospace',
                      fontSize: '0.8125rem',
                      color: '#142D4E',
                    }}
                  >
                    {r.value}
                  </Box>
                </Box>
              ))}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>Application Info</Typography>
              <Divider sx={{ mb: 2 }} />
              {APP_INFO.map((r) => (
                <Box key={r.label} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1.5, alignItems: 'flex-start', gap: 2 }}>
                  <Typography variant="body2" color="text.secondary" sx={{ flexShrink: 0 }}>
                    {r.label}
                  </Typography>
                  <Typography variant="body2" fontWeight={600} sx={{ textAlign: 'right' }}>
                    {r.value}
                  </Typography>
                </Box>
              ))}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Settings;
