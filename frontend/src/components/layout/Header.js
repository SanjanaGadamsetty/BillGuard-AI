import React, { useState, useEffect } from 'react';
import { Box, Typography } from '@mui/material';
import { useLocation } from 'react-router-dom';

const PAGE_NAMES = {
  '/': 'Overview',
  '/live-claims': 'Live Claims',
  '/analytics': 'Fraud Analytics',
  '/claim': 'Claim Analysis',
  '/providers': 'Provider Intelligence',
  '/investigations': 'Investigation Center',
  '/model-intelligence': 'Model Intelligence',
  '/financial-impact': 'Financial Impact',
  '/api-health': 'API Health',
  '/settings': 'Settings',
};

function Header() {
  const location = useLocation();
  const [apiStatus, setApiStatus] = useState('checking');
  const pageName = PAGE_NAMES[location.pathname] || 'BillGuard AI';

  useEffect(() => {
    setApiStatus('checking');
    const controller = new AbortController();
    fetch('http://localhost:8000/health', { signal: controller.signal })
      .then((r) => (r.ok ? setApiStatus('connected') : setApiStatus('disconnected')))
      .catch((err) => {
        if (err.name !== 'AbortError') setApiStatus('disconnected');
      });
    return () => controller.abort();
  }, []);

  const dotColor =
    apiStatus === 'connected'
      ? '#259B72'
      : apiStatus === 'disconnected'
      ? '#DC5555'
      : '#E5A33B';

  const statusText =
    apiStatus === 'connected'
      ? 'API Connected'
      : apiStatus === 'disconnected'
      ? 'API Offline'
      : 'Checking...';

  return (
    <Box
      sx={{
        height: 56,
        bgcolor: 'white',
        borderBottom: '1px solid #E5EAF1',
        display: 'flex',
        alignItems: 'center',
        px: 3,
        justifyContent: 'space-between',
        position: 'sticky',
        top: 0,
        zIndex: 100,
        flexShrink: 0,
      }}
    >
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
        <Typography variant="caption" color="text.secondary">
          BillGuard AI
        </Typography>
        <Typography variant="caption" color="text.secondary">
          ›
        </Typography>
        <Typography variant="body2" fontWeight={600} color="text.primary">
          {pageName}
        </Typography>
      </Box>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
        <Box
          sx={{
            width: 8,
            height: 8,
            borderRadius: '50%',
            bgcolor: dotColor,
            transition: 'background-color 0.3s',
          }}
        />
        <Typography variant="caption" color="text.secondary">
          {statusText}
        </Typography>
      </Box>
    </Box>
  );
}

export default Header;
