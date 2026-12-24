import React, { useState, useEffect } from 'react';
import {
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  CircularProgress,
  Alert,
  Paper
} from '@mui/material';
import {
  Assignment as AssignmentIcon,
  Warning as WarningIcon,
  AttachMoney as AttachMoneyIcon,
  TrendingUp as TrendingUpIcon
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';
import { getDashboardStats } from '../services/api';

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getDashboardStats('today');
      setStats(data);
    } catch (err) {
      setError('Could not load live data from the backend. The figures below are sample data, not real results.');
      // Set mock data for development
      setStats({
        total_claims: 1247,
        fraud_detected: 56,
        estimated_savings: 423456,
        fraud_rate: 4.5,
        fraud_by_type: [
          { type: 'Upcoding', count: 34 },
          { type: 'Phantom', count: 22 }
        ]
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          minHeight: '60vh'
        }}
      >
        <CircularProgress size={60} />
      </Box>
    );
  }

  return (
    <Box sx={{ mt: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom sx={{ mb: 4 }}>
        Dashboard
      </Typography>

      {error && (
        <Alert severity="warning" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* KPI Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {/* Total Claims Card */}
        <Grid size={{ xs: 12, md: 3 }}>
          <Card
            elevation={2}
            sx={{
              height: '100%',
              transition: 'transform 0.2s, box-shadow 0.2s',
              '&:hover': {
                transform: 'translateY(-4px)',
                boxShadow: 4
              }
            }}
          >
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <AssignmentIcon sx={{ fontSize: 40, color: '#1976d2', mr: 2 }} />
                <Typography variant="h6" color="text.secondary">
                  Total Claims Today
                </Typography>
              </Box>
              <Typography variant="h3" component="div" fontWeight="bold">
                {stats?.total_claims?.toLocaleString() || '0'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Fraud Detected Card */}
        <Grid size={{ xs: 12, md: 3 }}>
          <Card
            elevation={2}
            sx={{
              height: '100%',
              transition: 'transform 0.2s, box-shadow 0.2s',
              '&:hover': {
                transform: 'translateY(-4px)',
                boxShadow: 4
              }
            }}
          >
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <WarningIcon sx={{ fontSize: 40, color: '#f44336', mr: 2 }} />
                <Typography variant="h6" color="text.secondary">
                  Fraud Detected
                </Typography>
              </Box>
              <Typography
                variant="h3"
                component="div"
                fontWeight="bold"
                sx={{ color: '#f44336' }}
              >
                {stats?.fraud_detected?.toLocaleString() || '0'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Estimated Savings Card */}
        <Grid size={{ xs: 12, md: 3 }}>
          <Card
            elevation={2}
            sx={{
              height: '100%',
              transition: 'transform 0.2s, box-shadow 0.2s',
              '&:hover': {
                transform: 'translateY(-4px)',
                boxShadow: 4
              }
            }}
          >
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <AttachMoneyIcon sx={{ fontSize: 40, color: '#4caf50', mr: 2 }} />
                <Typography variant="h6" color="text.secondary">
                  Estimated Savings
                </Typography>
              </Box>
              <Typography
                variant="h3"
                component="div"
                fontWeight="bold"
                sx={{ color: '#4caf50' }}
              >
                ${(stats?.estimated_savings || 0).toLocaleString()}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Fraud Rate Card */}
        <Grid size={{ xs: 12, md: 3 }}>
          <Card
            elevation={2}
            sx={{
              height: '100%',
              transition: 'transform 0.2s, box-shadow 0.2s',
              '&:hover': {
                transform: 'translateY(-4px)',
                boxShadow: 4
              }
            }}
          >
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <TrendingUpIcon sx={{ fontSize: 40, color: '#ff9800', mr: 2 }} />
                <Typography variant="h6" color="text.secondary">
                  Fraud Rate
                </Typography>
              </Box>
              <Typography variant="h3" component="div" fontWeight="bold">
                {stats?.fraud_rate?.toFixed(1) || '0.0'}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Bar Chart */}
      <Grid container spacing={3}>
        <Grid size={12}>
          <Paper elevation={2} sx={{ p: 3 }}>
            <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
              Fraud Types Detected Today
            </Typography>
            <ResponsiveContainer width="100%" height={400}>
              <BarChart
                data={stats?.fraud_by_type || []}
                margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="type" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar
                  dataKey="count"
                  fill="#1976d2"
                  name="Fraud Count"
                  radius={[8, 8, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Dashboard;
