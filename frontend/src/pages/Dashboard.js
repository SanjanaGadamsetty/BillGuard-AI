import React, { useState, useEffect, useMemo, memo, useCallback } from 'react';
import {
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  CircularProgress,
  Alert,
  Paper,
  Button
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

const cardHoverSx = {
  height: '100%',
  transition: 'transform 0.2s, box-shadow 0.2s',
  '&:hover': { transform: 'translateY(-4px)', boxShadow: 4 }
};

const KpiCard = memo(({ icon, title, value, valueColor }) => (
  <Card elevation={2} sx={cardHoverSx}>
    <CardContent>
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
        {icon}
        <Typography variant="h6" color="text.secondary">
          {title}
        </Typography>
      </Box>
      <Typography variant="h3" component="div" fontWeight="bold" sx={valueColor ? { color: valueColor } : {}}>
        {value}
      </Typography>
    </CardContent>
  </Card>
));

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchDashboardData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getDashboardStats('today');
      setStats(data);
    } catch (err) {
      if (!err.response) {
        setError('Unable to connect to server. Please ensure the backend is running: python backend/main.py');
      } else {
        setError('Failed to load dashboard data. Please try again.');
      }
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
  }, []);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const chartData = useMemo(() => stats?.fraud_by_type || [], [stats]);

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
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
        <Alert
          severity="warning"
          sx={{ mb: 3 }}
          action={
            <Button color="inherit" size="small" onClick={fetchDashboardData}>
              Retry
            </Button>
          }
        >
          {error} Showing demo data.
        </Alert>
      )}

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={3}>
          <KpiCard
            icon={<AssignmentIcon sx={{ fontSize: 40, color: '#1976d2', mr: 2 }} />}
            title="Total Claims Today"
            value={stats?.total_claims?.toLocaleString() || '0'}
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <KpiCard
            icon={<WarningIcon sx={{ fontSize: 40, color: '#f44336', mr: 2 }} />}
            title="Fraud Detected"
            value={stats?.fraud_detected?.toLocaleString() || '0'}
            valueColor="#f44336"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <KpiCard
            icon={<AttachMoneyIcon sx={{ fontSize: 40, color: '#4caf50', mr: 2 }} />}
            title="Estimated Savings"
            value={`$${(stats?.estimated_savings || 0).toLocaleString()}`}
            valueColor="#4caf50"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <KpiCard
            icon={<TrendingUpIcon sx={{ fontSize: 40, color: '#ff9800', mr: 2 }} />}
            title="Fraud Rate"
            value={`${stats?.fraud_rate?.toFixed(1) || '0.0'}%`}
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Paper elevation={2} sx={{ p: 3 }}>
            <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
              Fraud Types Detected Today
            </Typography>
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="type" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="count" fill="#1976d2" name="Fraud Count" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Dashboard;
