import React, { lazy, Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Container,
  Box,
  CircularProgress
} from '@mui/material';
import { Dashboard as DashboardIcon, Assessment as AssessmentIcon } from '@mui/icons-material';

const Dashboard = lazy(() => import('./pages/Dashboard'));
const ClaimAnalysis = lazy(() => import('./pages/ClaimAnalysis'));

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
            component={NavLink}
            to="/"
            end
            startIcon={<DashboardIcon />}
            sx={{
              mr: 1,
              '&.active': {
                backgroundColor: 'rgba(255,255,255,0.18)',
                borderRadius: 1,
              },
            }}
          >
            Dashboard
          </Button>

          <Button
            color="inherit"
            component={NavLink}
            to="/claim"
            startIcon={<AssessmentIcon />}
            sx={{
              '&.active': {
                backgroundColor: 'rgba(255,255,255,0.18)',
                borderRadius: 1,
              },
            }}
          >
            Analyze Claim
          </Button>
        </Toolbar>
      </AppBar>

      {/* Main Content Area */}
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Suspense fallback={
          <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
            <CircularProgress size={60} />
          </Box>
        }>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/claim" element={<ClaimAnalysis />} />
          </Routes>
        </Suspense>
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
