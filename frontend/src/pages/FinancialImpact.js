import React from 'react';
import {
  Box, Typography, Card, CardContent, Grid, Alert, Divider, Chip,
} from '@mui/material';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip,
  ResponsiveContainer, Cell,
} from 'recharts';
import KpiCard from '../components/common/KpiCard';
import { AttachMoney, TrendingUp, Security, Warning } from '@mui/icons-material';

const ASSUMPTIONS = [
  { label: 'Annual Claims Volume', value: '1,000,000' },
  { label: 'Industry Fraud Rate', value: '4.5%' },
  { label: 'Avg Fraudulent Claim', value: '$234' },
  { label: 'Detection Rate', value: '70%' },
];

const SPECIALTY_DATA = [
  { name: 'Cardiology', savings: 1850000 },
  { name: 'Orthopedic', savings: 1420000 },
  { name: 'Internal Med', savings: 1180000 },
  { name: 'Surgery', savings: 980000 },
  { name: 'Family Practice', savings: 820000 },
  { name: 'Psychiatry', savings: 650000 },
  { name: 'Dermatology', savings: 420000 },
  { name: 'Pediatrics', savings: 380000 },
];

function FinancialImpact() {
  return (
    <Box>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" component="h1">Financial Impact</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
          Projected fraud prevention value and ROI analysis
        </Typography>
      </Box>

      <Alert severity="info" sx={{ mb: 3 }}>
        <strong>Disclaimer:</strong> These are projections for a hypothetical insurer based on published
        industry estimates. They do not represent realized savings.
      </Alert>

      {/* Assumptions */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>Model Assumptions</Typography>
          <Grid container spacing={2}>
            {ASSUMPTIONS.map((a) => (
              <Grid item xs={6} sm={3} key={a.label}>
                <Box sx={{ p: 1.5, bgcolor: '#EDF2F8', borderRadius: 2 }}>
                  <Typography variant="caption" color="text.secondary">{a.label}</Typography>
                  <Typography variant="subtitle1" fontWeight={700} color="primary.main">
                    {a.value}
                  </Typography>
                </Box>
              </Grid>
            ))}
          </Grid>
        </CardContent>
      </Card>

      {/* KPI projections */}
      <Grid container spacing={2.5} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<Warning />}
            title="Fraud Claims / Year"
            value="45,000"
            subtitle="1M × 4.5% rate"
            color="#DC5555"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<AttachMoney />}
            title="Annual Exposure"
            value="$10.5M"
            subtitle="45,000 × $234 avg"
            color="#E5A33B"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<Security />}
            title="Annual Prevention"
            value="$7.3M"
            subtitle="At 70% detection rate"
            color="#259B72"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KpiCard
            icon={<TrendingUp />}
            title="5-Year Savings"
            value="$42M"
            subtitle="ROI: 7,200%"
            color="#2878D0"
          />
        </Grid>
      </Grid>

      {/* Savings by specialty */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
            <Box>
              <Typography variant="h6">Estimated Savings by Specialty</Typography>
              <Typography variant="caption" color="text.secondary">
                Projected annual fraud prevention per specialty (illustrative)
              </Typography>
            </Box>
            <Chip label="Projected" size="small" sx={{ bgcolor: '#fdf7ec', color: '#E5A33B', fontWeight: 700 }} />
          </Box>
          <Box sx={{ height: 260 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={SPECIALTY_DATA} layout="vertical" margin={{ top: 5, right: 40, left: 80, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5EAF1" horizontal={false} />
                <XAxis
                  type="number"
                  tick={{ fontSize: 11, fill: '#64748B' }}
                  tickFormatter={(v) => `$${(v / 1000000).toFixed(1)}M`}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  type="category"
                  dataKey="name"
                  tick={{ fontSize: 11, fill: '#64748B' }}
                  axisLine={false}
                  tickLine={false}
                  width={80}
                />
                <RechartsTooltip formatter={(v) => [`$${v.toLocaleString()}`, 'Projected Savings']} />
                <Bar dataKey="savings" radius={[0, 6, 6, 0]}>
                  {SPECIALTY_DATA.map((_, i) => (
                    <Cell key={i} fill={i === 0 ? '#2878D0' : i === 1 ? '#DC5555' : '#16A6A0'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Box>
        </CardContent>
      </Card>

      {/* ROI breakdown */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>ROI Analysis (5-Year)</Typography>
          <Divider sx={{ mb: 2 }} />
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>Investment Estimate</Typography>
              {[
                { label: 'System Development', value: '$120,000' },
                { label: 'Annual Operations', value: '$58,000/yr' },
                { label: '5-Year Total Cost', value: '$410,000' },
              ].map((r) => (
                <Box key={r.label} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="body2" color="text.secondary">{r.label}</Typography>
                  <Typography variant="body2" fontWeight={700}>{r.value}</Typography>
                </Box>
              ))}
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>Return Estimate</Typography>
              {[
                { label: '5-Year Fraud Prevention', value: '$36.5M' },
                { label: 'Operational Savings', value: '$5.5M' },
                { label: 'Total 5-Year Return', value: '$42M' },
              ].map((r) => (
                <Box key={r.label} sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="body2" color="text.secondary">{r.label}</Typography>
                  <Typography variant="body2" fontWeight={700} color="success.main">{r.value}</Typography>
                </Box>
              ))}
              <Divider sx={{ my: 1 }} />
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="subtitle2">Net ROI</Typography>
                <Typography variant="subtitle2" color="success.main" fontWeight={700}>7,200%</Typography>
              </Box>
            </Grid>
          </Grid>
        </CardContent>
      </Card>
    </Box>
  );
}

export default FinancialImpact;
