import React from 'react';
import { Typography, Box } from '@mui/material';

function ClaimAnalysis() {
  return (
    <Box sx={{ mt: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Claim Analysis Page
      </Typography>
      <Typography variant="body1" color="text.secondary">
        This is the Claim Analysis placeholder. It will be built in Tasks 3.5 and 3.6.
      </Typography>
      <Typography variant="body2" sx={{ mt: 2 }}>
        This page will display:
      </Typography>
      <ul>
        <li>Left side: Claim submission form (10 input fields)</li>
        <li>Right side: Fraud prediction results with explanation</li>
        <li>Risk level badges (HIGH/MEDIUM/LOW)</li>
        <li>SHAP explanations for predictions</li>
      </ul>
    </Box>
  );
}

export default ClaimAnalysis;
