import React, { useState, useEffect, useCallback } from 'react';
import {
  Box, Typography, Card, CardContent, Button, Table, TableHead,
  TableBody, TableRow, TableCell, Chip, Alert,
} from '@mui/material';
import { Refresh } from '@mui/icons-material';
import { getRecentClaims } from '../services/api';
import EmptyState from '../components/common/EmptyState';
import LoadingState from '../components/common/LoadingState';
import RiskBadge from '../components/common/RiskBadge';
import GavelOutlinedIcon from '@mui/icons-material/GavelOutlined';

const RISK_ORDER = { HIGH: 0, MEDIUM: 1, LOW: 2 };

function InvestigationCenter() {
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchClaims = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getRecentClaims(50);
      const sorted = [...(data.claims || [])].sort(
        (a, b) => (RISK_ORDER[a.risk_level] ?? 3) - (RISK_ORDER[b.risk_level] ?? 3)
      );
      setClaims(sorted);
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
          <Typography variant="h4" component="h1">Investigation Center</Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Recent flagged claims prioritized by risk level for review
          </Typography>
        </Box>
        <Button startIcon={<Refresh />} onClick={fetchClaims} variant="outlined" size="small" disabled={loading}>
          Refresh
        </Button>
      </Box>

      <Alert severity="info" sx={{ mb: 2 }}>
        Investigation persistence is not yet enabled. Status labels are for UI demonstration only.
      </Alert>

      <Card>
        <CardContent>
          {loading ? (
            <LoadingState message="Loading investigation queue..." />
          ) : claims.length === 0 ? (
            <EmptyState
              icon={GavelOutlinedIcon}
              title="No claims in queue"
              description="Claims analyzed via the Claim Analysis page will appear here, sorted by risk level."
            />
          ) : (
            <Box sx={{ overflowX: 'auto' }}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Priority</TableCell>
                    <TableCell>Claim ID</TableCell>
                    <TableCell>Provider NPI</TableCell>
                    <TableCell>Procedure</TableCell>
                    <TableCell align="right">Amount</TableCell>
                    <TableCell>Date</TableCell>
                    <TableCell>Flags</TableCell>
                    <TableCell align="right">Fraud Prob</TableCell>
                    <TableCell align="center">Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {claims.map((c, i) => (
                    <TableRow key={c.claim_id || i} hover>
                      <TableCell>
                        <RiskBadge level={c.risk_level} />
                      </TableCell>
                      <TableCell>
                        <Typography variant="caption" fontFamily="monospace">{c.claim_id}</Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="caption" fontFamily="monospace">{c.provider_npi}</Typography>
                      </TableCell>
                      <TableCell><Typography variant="caption">{c.procedure_code}</Typography></TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">${c.claim_amount?.toFixed(2)}</Typography>
                      </TableCell>
                      <TableCell><Typography variant="caption">{c.date_of_service}</Typography></TableCell>
                      <TableCell>
                        <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                          {(c.flags || []).slice(0, 2).map((f, fi) => (
                            <Chip
                              key={fi}
                              label={f.replace(/_/g, ' ')}
                              size="small"
                              color="warning"
                              variant="outlined"
                              sx={{ fontSize: '0.65rem', height: 18 }}
                            />
                          ))}
                          {(c.flags || []).length > 2 && (
                            <Chip
                              label={`+${c.flags.length - 2}`}
                              size="small"
                              variant="outlined"
                              sx={{ fontSize: '0.65rem', height: 18, color: 'text.secondary' }}
                            />
                          )}
                        </Box>
                      </TableCell>
                      <TableCell align="right">
                        <Typography
                          variant="caption"
                          fontWeight={700}
                          color={c.risk_level === 'HIGH' ? 'error.main' : c.risk_level === 'MEDIUM' ? 'warning.main' : 'success.main'}
                        >
                          {(c.fraud_probability * 100).toFixed(0)}%
                        </Typography>
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label="Pending Review"
                          size="small"
                          sx={{ bgcolor: '#EDF2F8', color: '#64748B', fontSize: '0.65rem', height: 20 }}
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

export default InvestigationCenter;
