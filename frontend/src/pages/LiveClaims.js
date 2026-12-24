import React, { useState, useEffect, useCallback } from 'react';
import {
  Box, Typography, Card, CardContent, Button, Table, TableHead,
  TableBody, TableRow, TableCell, Chip,
} from '@mui/material';
import { Refresh, CheckCircle, Cancel } from '@mui/icons-material';
import { getRecentClaims } from '../services/api';
import EmptyState from '../components/common/EmptyState';
import LoadingState from '../components/common/LoadingState';
import RiskBadge from '../components/common/RiskBadge';
import ListAltOutlinedIcon from '@mui/icons-material/ListAltOutlined';

function LiveClaims() {
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchClaims = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getRecentClaims(20);
      setClaims(data.claims || []);
      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      setClaims([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchClaims();
  }, [fetchClaims]);

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 3 }}>
        <Box>
          <Typography variant="h4" component="h1">Live Claims</Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Most recent claims analyzed by the ML pipeline
            {lastUpdated && ` · Updated ${lastUpdated}`}
          </Typography>
        </Box>
        <Button startIcon={<Refresh />} onClick={fetchClaims} variant="outlined" size="small" disabled={loading}>
          {loading ? 'Loading...' : 'Refresh'}
        </Button>
      </Box>

      <Card>
        <CardContent>
          {loading ? (
            <LoadingState message="Loading recent claims..." />
          ) : claims.length === 0 ? (
            <EmptyState
              icon={ListAltOutlinedIcon}
              title="No claims analyzed yet"
              description="Claims submitted on the Claim Analysis page will appear here in real-time."
              action={
                <Button variant="contained" size="small" href="/claim">
                  Go to Claim Analysis
                </Button>
              }
            />
          ) : (
            <Box sx={{ overflowX: 'auto' }}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Claim ID</TableCell>
                    <TableCell>Provider NPI</TableCell>
                    <TableCell>Procedure</TableCell>
                    <TableCell>Specialty</TableCell>
                    <TableCell align="right">Amount</TableCell>
                    <TableCell>Date</TableCell>
                    <TableCell align="center">Risk</TableCell>
                    <TableCell>Verdict</TableCell>
                    <TableCell align="right">Fraud Prob</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {claims.map((c, i) => (
                    <TableRow key={c.claim_id || i} hover>
                      <TableCell>
                        <Typography variant="caption" fontFamily="monospace">{c.claim_id}</Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="caption" fontFamily="monospace">{c.provider_npi}</Typography>
                      </TableCell>
                      <TableCell><Typography variant="caption">{c.procedure_code}</Typography></TableCell>
                      <TableCell><Typography variant="caption">{c.specialty}</Typography></TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">${c.claim_amount?.toFixed(2)}</Typography>
                      </TableCell>
                      <TableCell><Typography variant="caption">{c.date_of_service}</Typography></TableCell>
                      <TableCell align="center"><RiskBadge level={c.risk_level} /></TableCell>
                      <TableCell>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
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
                            {c.prediction}
                          </Typography>
                        </Box>
                      </TableCell>
                      <TableCell align="right">
                        <Chip
                          label={`${(c.fraud_probability * 100).toFixed(0)}%`}
                          size="small"
                          sx={{
                            bgcolor:
                              c.risk_level === 'HIGH' ? '#fdecea' :
                              c.risk_level === 'MEDIUM' ? '#fdf7ec' : '#f0f9f5',
                            color:
                              c.risk_level === 'HIGH' ? '#DC5555' :
                              c.risk_level === 'MEDIUM' ? '#E5A33B' : '#259B72',
                            fontSize: '0.7rem',
                          }}
                        />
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

export default LiveClaims;
