import React from 'react';
import {
  Box,
  Typography,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Tooltip,
  IconButton,
} from '@mui/material';
import { useLocation, useNavigate } from 'react-router-dom';
import ShieldIcon from '@mui/icons-material/Shield';
import DashboardOutlinedIcon from '@mui/icons-material/DashboardOutlined';
import ListAltOutlinedIcon from '@mui/icons-material/ListAltOutlined';
import BarChartOutlinedIcon from '@mui/icons-material/BarChartOutlined';
import SearchOutlinedIcon from '@mui/icons-material/SearchOutlined';
import BusinessOutlinedIcon from '@mui/icons-material/BusinessOutlined';
import GavelOutlinedIcon from '@mui/icons-material/GavelOutlined';
import AccountTreeOutlinedIcon from '@mui/icons-material/AccountTreeOutlined';
import AccountBalanceOutlinedIcon from '@mui/icons-material/AccountBalanceOutlined';
import HealthAndSafetyOutlinedIcon from '@mui/icons-material/HealthAndSafetyOutlined';
import SettingsOutlinedIcon from '@mui/icons-material/SettingsOutlined';
import ChevronLeftIcon from '@mui/icons-material/ChevronLeft';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';

const NAV_GROUPS = [
  {
    label: 'MONITOR',
    items: [
      { label: 'Overview', icon: <DashboardOutlinedIcon fontSize="small" />, path: '/' },
      { label: 'Live Claims', icon: <ListAltOutlinedIcon fontSize="small" />, path: '/live-claims' },
      { label: 'Fraud Analytics', icon: <BarChartOutlinedIcon fontSize="small" />, path: '/analytics' },
    ],
  },
  {
    label: 'INVESTIGATE',
    items: [
      { label: 'Claim Analysis', icon: <SearchOutlinedIcon fontSize="small" />, path: '/claim' },
      { label: 'Provider Intelligence', icon: <BusinessOutlinedIcon fontSize="small" />, path: '/providers' },
      { label: 'Investigation Center', icon: <GavelOutlinedIcon fontSize="small" />, path: '/investigations' },
    ],
  },
  {
    label: 'INTELLIGENCE',
    items: [
      { label: 'Model Intelligence', icon: <AccountTreeOutlinedIcon fontSize="small" />, path: '/model-intelligence' },
      { label: 'Financial Impact', icon: <AccountBalanceOutlinedIcon fontSize="small" />, path: '/financial-impact' },
    ],
  },
  {
    label: 'SYSTEM',
    items: [
      { label: 'API Health', icon: <HealthAndSafetyOutlinedIcon fontSize="small" />, path: '/api-health' },
      { label: 'Settings', icon: <SettingsOutlinedIcon fontSize="small" />, path: '/settings' },
    ],
  },
];

function Sidebar({ open, onToggle }) {
  const location = useLocation();
  const navigate = useNavigate();

  const isActive = (path) => {
    if (path === '/') return location.pathname === '/';
    return location.pathname === path || location.pathname.startsWith(path + '/');
  };

  return (
    <Box
      sx={{
        position: 'fixed',
        top: 0,
        left: 0,
        bottom: 0,
        width: open ? 240 : 64,
        bgcolor: '#142D4E',
        zIndex: 1200,
        transition: 'width 0.2s ease',
        overflowX: 'hidden',
        display: 'flex',
        flexDirection: 'column',
        boxShadow: '2px 0 8px rgba(0,0,0,0.2)',
      }}
    >
      {/* Brand */}
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          px: 2,
          py: 1.5,
          minHeight: 64,
          borderBottom: '1px solid rgba(255,255,255,0.1)',
          gap: 1.5,
        }}
      >
        <ShieldIcon sx={{ color: '#4B91E2', fontSize: 26, flexShrink: 0 }} />
        {open && (
          <Box sx={{ flex: 1, minWidth: 0 }}>
            <Typography
              variant="subtitle1"
              fontWeight={700}
              noWrap
              sx={{ color: 'white', lineHeight: 1.2 }}
            >
              BillGuard AI
            </Typography>
            <Typography variant="caption" noWrap sx={{ color: 'rgba(255,255,255,0.5)' }}>
              Fraud Intelligence
            </Typography>
          </Box>
        )}
        <IconButton
          onClick={onToggle}
          size="small"
          sx={{
            color: 'rgba(255,255,255,0.6)',
            ml: open ? 0 : 'auto',
            '&:hover': { color: 'white', bgcolor: 'rgba(255,255,255,0.1)' },
          }}
        >
          {open ? <ChevronLeftIcon fontSize="small" /> : <ChevronRightIcon fontSize="small" />}
        </IconButton>
      </Box>

      {/* Nav Groups */}
      <Box sx={{ flex: 1, overflowY: 'auto', overflowX: 'hidden', py: 1 }}>
        {NAV_GROUPS.map((group) => (
          <Box key={group.label} sx={{ mb: 0.5 }}>
            {open && (
              <Typography
                sx={{
                  px: 2.5,
                  pt: 1.5,
                  pb: 0.5,
                  display: 'block',
                  color: 'rgba(255,255,255,0.4)',
                  fontSize: '0.65rem',
                  fontWeight: 700,
                  letterSpacing: '0.1em',
                  textTransform: 'uppercase',
                }}
              >
                {group.label}
              </Typography>
            )}
            {!open && <Box sx={{ pt: 1 }} />}
            <List dense disablePadding>
              {group.items.map((item) => {
                const active = isActive(item.path);
                const btn = (
                  <ListItemButton
                    onClick={() => navigate(item.path)}
                    sx={{
                      mx: 1,
                      mb: 0.25,
                      borderRadius: 1.5,
                      minHeight: 38,
                      bgcolor: active ? 'rgba(40,120,208,0.25)' : 'transparent',
                      borderLeft: active ? '3px solid #4B91E2' : '3px solid transparent',
                      '&:hover': {
                        bgcolor: active
                          ? 'rgba(40,120,208,0.35)'
                          : 'rgba(255,255,255,0.07)',
                      },
                      px: open ? 1.5 : 1,
                      justifyContent: open ? 'flex-start' : 'center',
                    }}
                  >
                    <ListItemIcon
                      sx={{
                        color: active ? '#4B91E2' : 'rgba(255,255,255,0.6)',
                        minWidth: open ? 34 : 'unset',
                        justifyContent: 'center',
                      }}
                    >
                      {item.icon}
                    </ListItemIcon>
                    {open && (
                      <ListItemText
                        primary={item.label}
                        primaryTypographyProps={{
                          fontSize: '0.8125rem',
                          fontWeight: active ? 600 : 400,
                          color: active ? 'white' : 'rgba(255,255,255,0.72)',
                          noWrap: true,
                        }}
                      />
                    )}
                  </ListItemButton>
                );

                return open ? (
                  <Box key={item.path}>{btn}</Box>
                ) : (
                  <Tooltip key={item.path} title={item.label} placement="right" arrow>
                    <Box>{btn}</Box>
                  </Tooltip>
                );
              })}
            </List>
          </Box>
        ))}
      </Box>
    </Box>
  );
}

export default Sidebar;
