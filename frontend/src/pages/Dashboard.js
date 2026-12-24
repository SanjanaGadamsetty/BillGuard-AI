import React, { useState, useEffect, useCallback, useMemo, memo } from 'react';
import {
  Box,
  Grid,
  Typography,
  Card,
  CardContent,
  Button,
  Paper,
  Chip,
  Alert,
  Divider,
  Table,
  TableHead,
  TableBody,
  TableRow,
  TableCell,
} from '@mui/material';
import {
  Refresh,
  TrendingUp,
  Warning,
  AttachMoney,
  Assignment,
  Business,
  Security,
  CheckCircle,
  Cancel,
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
} from 'recharts';
import { getDashboardStats, getModelsStatus, getRecentClaims } from '../services/api';
import KpiCard from '../components/common/KpiCard';
import EmptyState from '../components/common/EmptyState';
import RiskBadge from '../components/common/RiskBadge';

const CHART_COLORS = { Upcoding: '#DC5555', Phantom: '#E5A33B' };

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

const MODEL_LAYERS = [
  { title: 'Rules Engine', desc: '6 domain-specific fraud rules', weight: '20%', color: '#2878D0' },
  { title: 'Isolation Forest', desc: 'Unsupervised anomaly detection', weight: '20%', color: '#16A6A0' },
  { title: 'XGBoost', desc: '27-feature gradient boosting', weight: '60%', color: '#DC5555' },
];

const ChartTooltip = memo(({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <Paper sx={{ p: 1.5 }} elevation={3}>
      <Typography variant="subtitle2">{label}</Typography>
      <Typography variant="body2" color="primary">
        {payload[0].value} cases detected
      </Typography>
    </Paper>
  );
});

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [modelsStatus, setModelsStatus] = useState(null);
  const [recentClaims, setRecentClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [statsResult, modelsResult, claimsResult] = await Promise.allSettled([
        getDashboardStats('today'),
        getModelsStatus(),
        getRecentClaims(10),
      ]);
      if (statsResult.status === 'fulfilled') {
        setStats(statsResult.value);
      } else {
        setError('Could not load dashboard stats. Showing demo data.');
        setStats(FALLBACK_STATS);
      }
      if (modelsResult.status === 'fulfilled') setModelsStatus(modelsResult.value);
      if (claimsResult.status === 'fulfilled') setRecentClaims(claimsResult.value.claims || []);
      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      setError('Could not connect to server. Showing demo data.');
      setStats(FALLBACK_STATS);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const chartData = useMemo(() => stats?.fraud_by_type || [], [stats]);

  const fraudPercent = useMemo(() => {
    if (!stats?.fraud_rate) return '0.0';
    return stats.fraud_rate.toFixed(1);
  }, [stats]);

  return (
    <Box>
      {/* Page Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 3 }}>
        <Box>
          <Typography variant="h4" component="h1">
            Fraud Intelligence Overview
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Real-time healthcare billing fraud monitoring
            {lastUpdated && ` · Updated ${lastUpdated}`}
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          {modelsStatus?.models_loaded && (
            <Chip
              icon={<CheckCircle sx={{ fontSize: '14px !important', color: '#259B72 !important' }} />}
              label="Models Online"
              size="small"
              sx={{ bgcolor: '#f0f9f5', color: '#259B72', fontSize: '0.75rem' }}
            />
          )}
          <Button
            startIcon={<Refresh />}
            onClick={fetchData}
            variant="outlined"
            size="small"
            disabled={loading}
          >
            {loading ? 'Loading...' : 'Refresh'}
          </Button>
        </Box>
      </Box>

      {error && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {/* KPI Row 1 */}
      <Grid container spacing={2.5} sx={{ mb: 2.5 }}>
        <Grid item xs={12} sm={6} md={4}>
          <KpiCard
            icon={<Assignment />}
            title="Claims Analyzed Today"
            value={stats?.total_claims?.toLocaleString() || '—'}
            subtitle="Processed by ML pipeline"
            color="#2878D0"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <KpiCard
            icon={<Warning />}
            title="Fraud Detected"
            value={stats?.fraud_detected?.toLocaleString() || '—'}
            subtitle={`${fraudPercent}% of total claims`}
            color="#DC5555"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <KpiCard
            icon={<AttachMoney />}
            title="Estimated Savings"
            value={stats?.estimated_savings ? `$${stats.estimated_savings.toLocaleString()}` : '—'}
            subtitle="Fraud prevented today"
            color="#259B72"
          />
        </Grid>
      </Grid>

      {/* KPI Row 2 */}
      <Grid container spacing={2.5} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={4}>
          <KpiCard
            icon={<TrendingUp />}
            title="Fraud Rate"
            value={`${fraudPercent}%`}
            subtitle="Industry average: 3–10%"
            color="#E5A33B"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <KpiCard
            icon={<Business />}
            title="High-Risk Providers"
            value={stats?.high_risk_providers?.toString() ?? '—'}
            subtitle="Historical fraud rate > 10%"
            color="#16A6A0"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <KpiCard
            icon={<Security />}
            title="Avg Fraud Amount"
            value={stats?.avg_fraud_amount ? `$${stats.avg_fraud_amount.toFixed(0)}` : '—'}
            subtitle="Per fraudulent claim"
            color="#7c3aed"
          />
        </Grid>
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={2.5} sx={{ mb: 3 }}>
        {/* Fraud Type Chart */}
        <Grid item xs={12} md={7}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Fraud by Type
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Distribution of detected fraud patterns today
              </Typography>
              <Box sx={{ mt: 2, height: 200 }}>
                {chartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5EAF1" vertical={false} />
                      <XAxis dataKey="type" tick={{ fontSize: 12, fill: '#64748B' }} axisLine={false} tickLine={false} />
                      <YAxis tick={{ fontSize: 12, fill: '#64748B' }} axisLine={false} tickLine={false} />
                      <RechartsTooltip content={<ChartTooltip />} />
                      <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                        {chartData.map((entry) => (
                          <Cell
                            key={entry.type}
                            fill={CHART_COLORS[entry.type] || '#2878D0'}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <EmptyState title="No data" description="No fraud type data available." />
                )}
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* ML Ensemble Status */}
        <Grid item xs={12} md={5}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1.5 }}>
                <Typography variant="h6">ML Ensemble</Typography>
                <Chip label="AUC-ROC 92%" size="small" sx={{ bgcolor: '#f0f9f5', color: '#259B72', fontWeight: 700 }} />
              </Box>
              <Typography variant="caption" color="text.secondary">
                3-layer detection architecture
              </Typography>
              <Box sx={{ mt: 2 }}>
                {MODEL_LAYERS.map((layer, i) => (
                  <Box key={layer.title}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', py: 1 }}>
                      <Box>
                        <Typography variant="body2" fontWeight={600}>
                          {layer.title}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {layer.desc}
                        </Typography>
                      </Box>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Chip
                          label={layer.weight}
                          size="small"
                          sx={{ bgcolor: `${layer.color}1a`, color: layer.color, fontWeight: 700 }}
                        />
                        {modelsStatus?.models && (
                          <Chip
                            label={
                              modelsStatus.models[layer.title.toLowerCase().replace(' ', '_')] === 'loaded'
                                ? 'Online'
                                : 'Offline'
                            }
                            size="small"
                            sx={{
                              bgcolor:
                                modelsStatus.models[
                                  layer.title.toLowerCase().replace(' ', '_')
                                ] === 'loaded'
                                  ? '#f0f9f5'
                                  : '#fdecea',
                              color:
                                modelsStatus.models[
                                  layer.title.toLowerCase().replace(' ', '_')
                                ] === 'loaded'
                                  ? '#259B72'
                                  : '#DC5555',
                              height: 18,
                              fontSize: '0.65rem',
                            }}
                          />
                        )}
                      </Box>
                    </Box>
                    {i < MODEL_LAYERS.length - 1 && <Divider />}
                  </Box>
                ))}
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Recent Claims */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Recent Analyzed Claims
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Most recent predictions from the ML pipeline
          </Typography>
          {recentClaims.length === 0 ? (
            <EmptyState
              icon={Assignment}
              title="No claims yet"
              description="Claims analyzed via the Claim Analysis page will appear here."
            />
          ) : (
            <Box sx={{ mt: 2, overflowX: 'auto' }}>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Claim ID</TableCell>
                    <TableCell>Provider NPI</TableCell>
                    <TableCell>Procedure</TableCell>
                    <TableCell align="right">Amount</TableCell>
                    <TableCell>Date</TableCell>
                    <TableCell align="center">Risk</TableCell>
                    <TableCell align="right">Fraud Prob</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {recentClaims.map((c, i) => (
                    <TableRow key={c.claim_id || i} hover>
                      <TableCell>
                        <Typography variant="caption" fontFamily="monospace">
                          {c.claim_id}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="caption" fontFamily="monospace">
                          {c.provider_npi}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="caption">{c.procedure_code}</Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">${c.claim_amount?.toFixed(2)}</Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="caption">{c.date_of_service}</Typography>
                      </TableCell>
                      <TableCell align="center">
                        <RiskBadge level={c.risk_level} />
                      </TableCell>
                      <TableCell align="right">
                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: 0.5 }}>
                          {c.prediction === 'FRAUD' ? (
                            <Cancel sx={{ fontSize: 14, color: '#DC5555' }} />
                          ) : (
                            <CheckCircle sx={{ fontSize: 14, color: '#259B72' }} />
                          )}
                          <Typography
                            variant="caption"
                            fontWeight={600}
                            color={c.prediction === 'FRAUD' ? 'error.main' : 'success.main'}
                          >
                            {(c.fraud_probability * 100).toFixed(0)}%
                          </Typography>
                        </Box>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </Box>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}

export default Dashboard;
