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
  Button,
  Divider,
  Chip,
} from '@mui/material';
import {
  Assignment,
  Warning,
  AttachMoney,
  TrendingUp,
  Business,
  Security,
  AccountTree,
  Refresh,
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
  Cell,
  LabelList,
} from 'recharts';
import { getDashboardStats } from '../services/api';

const cardHoverSx = {
  height: '100%',
  transition: 'transform 0.2s, box-shadow 0.2s',
  '&:hover': { transform: 'translateY(-4px)', boxShadow: 4 },
};

const KpiCard = memo(({ icon, title, value, subtitle, valueColor, accent }) => (
  <Card elevation={2} sx={{ ...cardHoverSx, borderTop: `4px solid ${accent}` }}>
    <CardContent>
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
        {icon}
        <Typography variant="subtitle2" color="text.secondary" fontWeight="medium">
          {title}
        </Typography>
      </Box>
      <Typography
        variant="h3"
        component="div"
        fontWeight="bold"
        sx={valueColor ? { color: valueColor } : {}}
      >
        {value}
      </Typography>
      {subtitle && (
        <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
          {subtitle}
        </Typography>
      )}
    </CardContent>
  </Card>
));

const CHART_COLORS = { Upcoding: '#f44336', Phantom: '#ff9800' };

const ChartTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <Paper sx={{ p: 1.5 }} elevation={3}>
      <Typography variant="subtitle2" fontWeight="bold">
        {label}
      </Typography>
      <Typography variant="body2" color="primary">
        {payload[0].value} cases detected
      </Typography>
    </Paper>
  );
};

const MODEL_LAYERS = [
  {
    emoji: '📋',
    title: 'Rules Engine',
    desc: '6 domain-specific fraud rules',
    weight: '20%',
    color: '#1976d2',
  },
  {
    emoji: '🔍',
    title: 'Isolation Forest',
    desc: 'Unsupervised anomaly detection',
    weight: '20%',
    color: '#7b1fa2',
  },
  {
    emoji: '🚀',
    title: 'XGBoost',
    desc: '27-feature gradient boosting',
    weight: '60%',
    color: '#c62828',
  },
];

const FALLBACK_STATS = {
  total_claims: 1247,
  fraud_detected: 56,
  estimated_savings: 423456,
  fraud_rate: 4.5,
  high_risk_providers: 12,
  avg_fraud_amount: 234,
  fraud_by_type: [
    { type: 'Upcoding', count: 34 },
    { type: 'Phantom', count: 22 },
  ],
};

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
        setError(
          'Unable to connect to server. Please ensure the backend is running: python backend/main.py'
        );
      } else {
        setError('Failed to load dashboard data. Please try again.');
      }
      setStats(FALLBACK_STATS);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const chartData = useMemo(() => stats?.fraud_by_type || [], [stats]);

  const fraudPercent = useMemo(() => {
    if (!stats?.total_claims || !stats?.fraud_detected) return '0.0';
    return ((stats.fraud_detected / stats.total_claims) * 100).toFixed(1);
  }, [stats]);

  if (loading) {
    return (
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          alignItems: 'center',
          minHeight: '60vh',
          gap: 2,
        }}
      >
        <CircularProgress size={60} />
        <Typography color="text.secondary">Loading dashboard data…</Typography>
      </Box>
    );
  }

  const updatedAt = stats?.last_updated
    ? new Date(stats.last_updated).toLocaleTimeString()
    : null;

  return (
    <Box sx={{ mt: 4 }}>
      {/* Page header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 4 }}>
        <Box>
          <Typography variant="h4" component="h1" fontWeight="bold">
            Fraud Detection Dashboard
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Real-time healthcare billing fraud monitoring
            {updatedAt && ` · Last updated ${updatedAt}`}
          </Typography>
        </Box>
        <Button
          startIcon={<Refresh />}
          onClick={fetchDashboardData}
          variant="outlined"
          size="small"
        >
          Refresh
        </Button>
      </Box>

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

      {/* KPI row 1 */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<Assignment sx={{ fontSize: 36, color: '#1976d2', mr: 1.5 }} />}
            title="Claims Analyzed Today"
            value={stats?.total_claims?.toLocaleString() || '0'}
            subtitle="Processed by ML pipeline"
            accent="#1976d2"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<Warning sx={{ fontSize: 36, color: '#f44336', mr: 1.5 }} />}
            title="Fraud Detected"
            value={stats?.fraud_detected?.toLocaleString() || '0'}
            subtitle={`${fraudPercent}% of total claims`}
            valueColor="#f44336"
            accent="#f44336"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<AttachMoney sx={{ fontSize: 36, color: '#4caf50', mr: 1.5 }} />}
            title="Estimated Savings"
            value={`$${(stats?.estimated_savings || 0).toLocaleString()}`}
            subtitle="Fraud prevented today"
            valueColor="#4caf50"
            accent="#4caf50"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<TrendingUp sx={{ fontSize: 36, color: '#ff9800', mr: 1.5 }} />}
            title="Fraud Rate"
            value={`${stats?.fraud_rate?.toFixed(1) || '0.0'}%`}
            subtitle="Industry average: 3–10%"
            accent="#ff9800"
          />
        </Grid>
      </Grid>

      {/* KPI row 2 */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<Business sx={{ fontSize: 36, color: '#7b1fa2', mr: 1.5 }} />}
            title="High-Risk Providers"
            value={stats?.high_risk_providers?.toString() ?? '—'}
            subtitle="Historical fraud rate > 10%"
            accent="#7b1fa2"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<Security sx={{ fontSize: 36, color: '#c62828', mr: 1.5 }} />}
            title="Avg Fraud Amount"
            value={
              stats?.avg_fraud_amount
                ? `$${stats.avg_fraud_amount.toFixed(0)}`
                : '—'
            }
            subtitle="Per fraudulent claim"
            valueColor="#c62828"
            accent="#c62828"
          />
        </Grid>
      </Grid>

      {/* Chart + model info */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={7}>
          <Paper elevation={2} sx={{ p: 3 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Fraud by Type — Today
            </Typography>
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 2 }}>
              Upcoding: billing higher codes than justified · Phantom: billing for
              services not rendered
            </Typography>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart
                data={chartData}
                margin={{ top: 24, right: 30, left: 10, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="type" tick={{ fontWeight: 600 }} />
                <YAxis allowDecimals={false} />
                <RechartsTooltip content={<ChartTooltip />} />
                <Bar dataKey="count" radius={[8, 8, 0, 0]} name="Cases">
                  {chartData.map((entry) => (
                    <Cell
                      key={entry.type}
                      fill={CHART_COLORS[entry.type] || '#1976d2'}
                    />
                  ))}
                  <LabelList
                    dataKey="count"
                    position="top"
                    style={{ fontWeight: 'bold', fontSize: 14 }}
                  />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        <Grid item xs={12} md={5}>
          <Paper elevation={2} sx={{ p: 3, height: '100%' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <AccountTree sx={{ mr: 1, color: '#1976d2' }} />
              <Typography variant="h6" fontWeight="bold">
                3-Layer Detection Engine
              </Typography>
            </Box>
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 2 }}>
              Ensemble of three models — each contributes a weighted vote
            </Typography>

            {MODEL_LAYERS.map((layer, i) => (
              <Box key={layer.title}>
                <Box sx={{ display: 'flex', alignItems: 'center', py: 1.5 }}>
                  <Box
                    sx={{
                      width: 42,
                      height: 42,
                      borderRadius: '50%',
                      backgroundColor: layer.color + '18',
                      border: `2px solid ${layer.color}`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      mr: 2,
                      flexShrink: 0,
                      fontSize: 20,
                    }}
                  >
                    {layer.emoji}
                  </Box>
                  <Box sx={{ flexGrow: 1 }}>
                    <Typography variant="subtitle2" fontWeight="bold">
                      Layer {i + 1}: {layer.title}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {layer.desc}
                    </Typography>
                  </Box>
                  <Chip
                    label={layer.weight}
                    size="small"
                    sx={{
                      bgcolor: layer.color + '18',
                      color: layer.color,
                      fontWeight: 'bold',
                      fontSize: '0.75rem',
                    }}
                  />
                </Box>
                {i < MODEL_LAYERS.length - 1 && <Divider />}
              </Box>
            ))}

            <Divider sx={{ my: 1.5 }} />
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="caption" color="text.secondary">
                Ensemble AUC-ROC score
              </Typography>
              <Chip label="92%" size="small" color="success" sx={{ fontWeight: 'bold' }} />
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Dashboard;
