import React, { lazy, Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider } from '@mui/material/styles';
import { CssBaseline, CircularProgress, Box } from '@mui/material';
import theme from './theme';
import AppLayout from './components/layout/AppLayout';

const Dashboard = lazy(() => import('./pages/Dashboard'));
const ClaimAnalysis = lazy(() => import('./pages/ClaimAnalysis'));
const LiveClaims = lazy(() => import('./pages/LiveClaims'));
const FraudAnalytics = lazy(() => import('./pages/FraudAnalytics'));
const ProviderIntelligence = lazy(() => import('./pages/ProviderIntelligence'));
const InvestigationCenter = lazy(() => import('./pages/InvestigationCenter'));
const ModelIntelligence = lazy(() => import('./pages/ModelIntelligence'));
const FinancialImpact = lazy(() => import('./pages/FinancialImpact'));
const ApiHealth = lazy(() => import('./pages/ApiHealth'));
const Settings = lazy(() => import('./pages/Settings'));

function PageLoading() {
  return (
    <Box
      sx={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '50vh',
      }}
    >
      <CircularProgress />
    </Box>
  );
}

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Suspense fallback={<PageLoading />}>
          <Routes>
            <Route element={<AppLayout />}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/live-claims" element={<LiveClaims />} />
              <Route path="/analytics" element={<FraudAnalytics />} />
              <Route path="/claim" element={<ClaimAnalysis />} />
              <Route path="/providers" element={<ProviderIntelligence />} />
              <Route path="/investigations" element={<InvestigationCenter />} />
              <Route path="/model-intelligence" element={<ModelIntelligence />} />
              <Route path="/financial-impact" element={<FinancialImpact />} />
              <Route path="/api-health" element={<ApiHealth />} />
              <Route path="/settings" element={<Settings />} />
            </Route>
          </Routes>
        </Suspense>
      </Router>
    </ThemeProvider>
  );
}

export default App;
