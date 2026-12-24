import React from 'react';
import { Typography, Container, Box } from '@mui/material';

function App() {
  return (
    <Container>
      <Box sx={{ mt: 4, mb: 4 }}>
        <Typography variant="h3" component="h1" gutterBottom>
          🏥 BillGuard AI
        </Typography>
        <Typography variant="h5" color="text.secondary" gutterBottom>
          Healthcare Billing Fraud Detection
        </Typography>
        <Typography variant="body1" sx={{ mt: 2 }}>
          ✅ React App Running Successfully!
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Frontend setup complete - Ready for Task 3.3 (Routing)
        </Typography>

        <Box sx={{ mt: 3, p: 2, bgcolor: 'success.light', borderRadius: 1 }}>
          <Typography variant="subtitle1">
            <strong>Dependencies Installed:</strong>
          </Typography>
          <ul>
            <li>✅ React</li>
            <li>✅ Material-UI (@mui/material)</li>
            <li>✅ Material Icons (@mui/icons-material)</li>
            <li>✅ Recharts (data visualization)</li>
            <li>✅ Axios (API calls)</li>
            <li>✅ React Router (navigation)</li>
          </ul>
        </Box>

        <Box sx={{ mt: 3, p: 2, bgcolor: 'info.light', borderRadius: 1 }}>
          <Typography variant="subtitle1">
            <strong>Folder Structure:</strong>
          </Typography>
          <Typography variant="body2" component="pre" sx={{ fontFamily: 'monospace' }}>
{`frontend/src/
├── App.js           ✅ (you are here)
├── pages/           ✅ (created)
├── components/      ✅ (created)
└── services/        ✅ (created)`}
          </Typography>
        </Box>
      </Box>
    </Container>
  );
}

export default App;
