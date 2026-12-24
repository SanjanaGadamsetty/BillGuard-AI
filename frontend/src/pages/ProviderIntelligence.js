import React, { useState, useEffect, useCallback } from 'react';
import {
  Box, Typography, Card, CardContent, Button, Table, TableHead,
  TableBody, TableRow, TableCell, TextField, MenuItem, Alert, InputAdornment,
} from '@mui/material';
import { Refresh, Search } from '@mui/icons-material';
import { getProviders } from '../services/api';
import EmptyState from '../components/common/EmptyState';
import LoadingState from '../components/common/LoadingState';
import RiskBadge from '../components/common/RiskBadge';
import BusinessOutlinedIcon from '@mui/icons-material/BusinessOutlined';

const getRiskLevel = (rate) => {
  if (rate > 0.1) return 'HIGH';
  if (rate > 0.05) return 'MEDIUM';
  return 'LOW';
};

function ProviderIntelligence() {
  const [providers, setProviders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [search, setSearch] = useState('');
  const [riskFilter, setRiskFilter] = useState('ALL');
  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchProviders = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getProviders(50);
      setProviders(data.providers || []);
      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      setError('Could not load provider data. Ensure the backend is running and models are loaded.');
      setProviders([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchProviders();
  }, [fetchProviders]);

  const filtered = providers.filter((p) => {
    const matchSearch = !search || p.npi.includes(search);
    const level = getRiskLevel(p.fraud_rate);
    const matchRisk = riskFilter === 'ALL' || level === riskFilter;
    return matchSearch && matchRisk;
  });

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 3 }}>
        <Box>
          <Typography variant="h4" component="h1">Provider Intelligence</Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Provider fraud risk profiles from training dataset
            {lastUpdated && ` · Updated ${lastUpdated}`}
          </Typography>
        </Box>
        <Button startIcon={<Refresh />} onClick={fetchProviders} variant="outlined" size="small" disabled={loading}>
          Refresh
        </Button>
      </Box>

      {error && (
        <Alert severity="warning" sx={{ mb: 2 }}>{error}</Alert>
      )}

      <Card>
        <CardContent>
          {/* Filters */}
          <Box sx={{ display: 'flex', gap: 2, mb: 2.5, flexWrap: 'wrap' }}>
            <TextField
              placeholder="Search by NPI..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              sx={{ width: 220 }}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <Search sx={{ fontSize: 18, color: 'text.secondary' }} />
                  </InputAdornment>
                ),
              }}
            />
            <TextField
              select
              label="Risk Level"
              value={riskFilter}
              onChange={(e) => setRiskFilter(e.target.value)}
              sx={{ width: 140 }}
            >
              <MenuItem value="ALL">All Levels</MenuItem>
              <MenuItem value="HIGH">HIGH</MenuItem>
              <MenuItem value="MEDIUM">MEDIUM</MenuItem>
              <MenuItem value="LOW">LOW</MenuItem>
            </TextField>
            <Typography variant="caption" color="text.secondary" sx={{ alignSelf: 'center', ml: 'auto' }}>
              {filtered.length} providers shown
            </Typography>
          </Box>

          {loading ? (
            <LoadingState message="Loading provider profiles..." />
          ) : providers.length === 0 ? (
            <EmptyState
              icon={BusinessOutlinedIcon}
              title="No provider data"
              description="Provider intelligence requires models to be loaded on the backend."
            />
          ) : (
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Provider NPI</TableCell>
                    <TableCell align="right">Volume</TableCell>
                    <TableCell align="right">Fraud Rate</TableCell>
                    <TableCell align="right">Avg Amount</TableCell>
                    <TableCell align="right">99215 Rate</TableCell>
                    <TableCell align="right">Weekend Rate</TableCell>
                    <TableCell align="center">Risk Level</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {filtered.map((p) => (
                    <TableRow key={p.npi} hover>
                      <TableCell>
                        <Typography variant="caption" fontFamily="monospace">{p.npi}</Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">{p.volume?.toLocaleString()}</Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography
                          variant="caption"
                          fontWeight={700}
                          color={p.fraud_rate > 0.1 ? 'error.main' : p.fraud_rate > 0.05 ? 'warning.main' : 'success.main'}
                        >
                          {(p.fraud_rate * 100).toFixed(1)}%
                        </Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">${p.avg_amount?.toFixed(0)}</Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">{(p.rate_99215 * 100).toFixed(1)}%</Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">{(p.weekend_rate * 100).toFixed(1)}%</Typography>
                      </TableCell>
                      <TableCell align="center">
                        <RiskBadge level={getRiskLevel(p.fraud_rate)} />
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

export default ProviderIntelligence;
