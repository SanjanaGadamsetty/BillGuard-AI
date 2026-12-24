import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Container,
  Box
} from '@mui/material';
import { Dashboard as DashboardIcon, Assessment as AssessmentIcon } from '@mui/icons-material';

// Import page components
import Dashboard from './pages/Dashboard';
import ClaimAnalysis from './pages/ClaimAnalysis';

function App() {
  return (
    <Router>
      {/* Navigation Bar */}
      <AppBar position="static">
        <Toolbar>
          {/* App Title */}
          <Typography
            variant="h6"
            component="div"
            sx={{ flexGrow: 1, fontWeight: 'bold' }}
          >
            🏥 BillGuard AI
          </Typography>

          {/* Navigation Buttons */}
          <Button
            color="inherit"
            component={Link}
            to="/"
            startIcon={<DashboardIcon />}
            sx={{ mr: 2 }}
          >
            Dashboard
          </Button>

          <Button
            color="inherit"
            component={Link}
            to="/claim"
            startIcon={<AssessmentIcon />}
          >
            Analyze Claim
          </Button>
        </Toolbar>
      </AppBar>

      {/* Main Content Area */}
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Routes>
          {/* Dashboard Route */}
          <Route path="/" element={<Dashboard />} />

          {/* Claim Analysis Route */}
          <Route path="/claim" element={<ClaimAnalysis />} />

          {/* Provider Profile Route (Optional - for Task 3.9) */}
          {/* <Route path="/provider/:npi" element={<ProviderProfile />} /> */}
        </Routes>
      </Container>

      {/* Footer */}
      <Box
        component="footer"
        sx={{
          py: 3,
          px: 2,
          mt: 'auto',
          backgroundColor: (theme) =>
            theme.palette.mode === 'light'
              ? theme.palette.grey[200]
              : theme.palette.grey[800],
        }}
      >
        <Container maxWidth="lg">
          <Typography variant="body2" color="text.secondary" align="center">
            BillGuard AI - Healthcare Billing Fraud Detection System
          </Typography>
          <Typography variant="caption" color="text.secondary" align="center" display="block">
            EXL × IIT Madras Shaastra 2027 Hackathon | Team: Skewed & Confused
          </Typography>
        </Container>
      </Box>
    </Router>
  );
}

export default App;
