import React, { useState, useEffect, useCallback } from 'react';
import {
  Box, Typography, Card, CardContent, Grid, Tabs, Tab, Alert,
} from '@mui/material';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip,
  ResponsiveContainer, Cell, LineChart, Line,
} from 'recharts';
import { getDashboardStats } from '../services/api';
import KpiCard from '../components/common/KpiCard';
import EmptyState from '../components/common/EmptyState';
import LoadingState from '../components/common/LoadingState';
import { Warning, TrendingUp, Assignment, AttachMoney } from '@mui/icons-material';
import BarChartOutlinedIcon from '@mui/icons-material/BarChartOutlined';

const PERIODS = ['today', 'week', 'month'];
const PERIOD_LABELS = { today: 'Today', week: 'This Week', month: 'This Month' };
const CHART_COLORS = { Upcoding: '#DC5555', Phantom: '#E5A33B' };

function FraudAnalytics() {
  const [period, setPeriod] = useState('today');
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchStats = useCallback(async (p) => {
    setLoading(true);
    setError(null);
    try {
      const data = await getDashboardStats(p);
      setStats(data);
    } catch (err) {
      setError('Could not load analytics data. Please ensure the backend is running.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStats(period);
  }, [fetchStats, period]);

  const trendData = stats?.trends?.map((t) => ({
    label: t.time || t.date || t.week || '',
    fraud: t.fraud_count,
  })) || [];

  return (
    <Box>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" component="h1">Fraud Analytics</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
          Fraud detection patterns and trends by time period
        </Typography>
      </Box>

      {/* Period Tabs */}
      <Card sx={{ mb: 3 }}>
        <Tabs
          value={period}
          onChange={(e, v) => setPeriod(v)}
          sx={{ px: 2, borderBottom: '1px solid #E5EAF1' }}
        >
          {PERIODS.map((p) => (
            <Tab key={p} value={p} label={PERIOD_LABELS[p]} sx={{ textTransform: 'none', fontWeight: 600 }} />
          ))}
        </Tabs>

        {loading ? (
          <CardContent><LoadingState message="Loading analytics..." /></CardContent>
        ) : error ? (
          <CardContent>
            <Alert severity="warning">{error}</Alert>
          </CardContent>
        ) : (
          <CardContent>
            {/* KPI summary */}
            <Grid container spacing={2} sx={{ mb: 3 }}>
              <Grid item xs={6} sm={3}>
                <KpiCard
                  icon={<Assignment />}
                  title="Total Claims"
                  value={stats?.total_claims?.toLocaleString() || '—'}
                  color="#2878D0"
                />
              </Grid>
              <Grid item xs={6} sm={3}>
                <KpiCard
                  icon={<Warning />}
                  title="Fraud Detected"
                  value={stats?.fraud_detected?.toLocaleString() || '—'}
                  color="#DC5555"
                />
              </Grid>
              <Grid item xs={6} sm={3}>
                <KpiCard
                  icon={<TrendingUp />}
                  title="Fraud Rate"
                  value={`${stats?.fraud_rate?.toFixed(1) || '0.0'}%`}
                  color="#E5A33B"
                />
              </Grid>
              <Grid item xs={6} sm={3}>
                <KpiCard
                  icon={<AttachMoney />}
                  title="Avg Fraud Amount"
                  value={stats?.avg_fraud_amount ? `$${stats.avg_fraud_amount.toFixed(0)}` : '—'}
                  color="#259B72"
                />
              </Grid>
            </Grid>

            <Grid container spacing={3}>
              {/* Fraud type distribution */}
              <Grid item xs={12} md={5}>
                <Typography variant="subtitle1" sx={{ mb: 1.5 }}>Fraud Type Distribution</Typography>
                {stats?.fraud_by_type?.length > 0 ? (
                  <Box sx={{ height: 220 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={stats.fraud_by_type} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#E5EAF1" vertical={false} />
                        <XAxis dataKey="type" tick={{ fontSize: 12, fill: '#64748B' }} axisLine={false} tickLine={false} />
                        <YAxis tick={{ fontSize: 12, fill: '#64748B' }} axisLine={false} tickLine={false} />
                        <RechartsTooltip />
                        <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                          {stats.fraud_by_type.map((entry) => (
                            <Cell key={entry.type} fill={CHART_COLORS[entry.type] || '#2878D0'} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </Box>
                ) : (
                  <EmptyState icon={BarChartOutlinedIcon} title="No data" description="No fraud type data available." />
                )}
              </Grid>

              {/* Trends */}
              <Grid item xs={12} md={7}>
                <Typography variant="subtitle1" sx={{ mb: 1.5 }}>Fraud Detection Trend</Typography>
                {trendData.length > 0 ? (
                  <Box sx={{ height: 220 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={trendData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#E5EAF1" />
                        <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#64748B' }} axisLine={false} tickLine={false} />
                        <YAxis tick={{ fontSize: 12, fill: '#64748B' }} axisLine={false} tickLine={false} />
                        <RechartsTooltip />
                        <Line
                          type="monotone"
                          dataKey="fraud"
                          stroke="#2878D0"
                          strokeWidth={2}
                          dot={{ r: 4, fill: '#2878D0' }}
                          activeDot={{ r: 6 }}
                          name="Fraud Count"
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </Box>
                ) : (
                  <EmptyState icon={BarChartOutlinedIcon} title="No trend data" description="No trend data available for this period." />
                )}
              </Grid>
            </Grid>

            {/* Specialty note */}
            <Box sx={{ mt: 3, p: 2, bgcolor: '#EDF2F8', borderRadius: 2, border: '1px solid #E5EAF1' }}>
              <Typography variant="caption" color="text.secondary">
                Specialty breakdown requires extended backend data collection. Navigate to Provider Intelligence for provider-level analytics.
              </Typography>
            </Box>
          </CardContent>
        )}
      </Card>
    </Box>
  );
}

export default FraudAnalytics;
