import React from 'react';
import { Chip } from '@mui/material';

const RISK_STYLES = {
  HIGH: { bgcolor: '#fdecea', color: '#DC5555' },
  MEDIUM: { bgcolor: '#fdf7ec', color: '#E5A33B' },
  LOW: { bgcolor: '#f0f9f5', color: '#259B72' },
};

function RiskBadge({ level }) {
  const style = RISK_STYLES[level] || { bgcolor: '#f5f5f5', color: '#64748B' };
  return (
    <Chip
      label={level || 'UNKNOWN'}
      size="small"
      sx={{
        bgcolor: style.bgcolor,
        color: style.color,
        fontWeight: 700,
        fontSize: '0.7rem',
        height: 22,
      }}
    />
  );
}

export default RiskBadge;
