import React from 'react';
import { Typography, Box } from '@mui/material';

function Dashboard() {
  return (
    <Box sx={{ mt: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Dashboard Page
      </Typography>
      <Typography variant="body1" color="text.secondary">
        This is the Dashboard placeholder. It will be built in Task 3.4.
      </Typography>
      <Typography variant="body2" sx={{ mt: 2 }}>
        This page will display:
      </Typography>
      <ul>
        <li>KPI cards (Total Claims, Fraud Detected, Savings, Fraud Rate)</li>
        <li>Fraud types chart (Upcoding vs Phantom)</li>
        <li>Recent high-risk claims table</li>
      </ul>
    </Box>
  );
}

export default Dashboard;
