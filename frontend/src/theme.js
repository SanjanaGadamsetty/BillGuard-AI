import { createTheme } from '@mui/material/styles';

const theme = createTheme({
  palette: {
    primary: {
      main: '#2878D0',
      light: '#4B91E2',
      dark: '#1a5fa0',
    },
    secondary: {
      main: '#16A6A0',
    },
    success: {
      main: '#259B72',
    },
    warning: {
      main: '#E5A33B',
    },
    error: {
      main: '#DC5555',
    },
    background: {
      default: '#F5F8FC',
      paper: '#FFFFFF',
    },
    text: {
      primary: '#142D4E',
      secondary: '#64748B',
    },
  },
  typography: {
    fontFamily: '"Inter", "DM Sans", "Roboto", "Helvetica Neue", Arial, sans-serif',
    h4: { fontWeight: 700 },
    h5: { fontWeight: 600 },
    h6: { fontWeight: 600 },
    subtitle1: { fontWeight: 600 },
    subtitle2: { fontWeight: 600 },
  },
  shape: {
    borderRadius: 10,
  },
  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          border: '1px solid #E5EAF1',
          borderRadius: 12,
          boxShadow: '0 1px 4px rgba(20,45,78,0.08)',
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          border: '1px solid #E5EAF1',
          boxShadow: '0 1px 4px rgba(20,45,78,0.08)',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: 'none',
          fontWeight: 600,
          borderRadius: 8,
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 6,
          fontWeight: 600,
        },
      },
    },
    MuiTextField: {
      defaultProps: {
        size: 'small',
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: {
          fontWeight: 700,
          fontSize: '0.75rem',
          letterSpacing: '0.05em',
          textTransform: 'uppercase',
          backgroundColor: '#F5F8FC',
          color: '#64748B',
        },
      },
    },
    MuiTableRow: {
      styleOverrides: {
        root: {
          '&:last-child td, &:last-child th': {
            border: 0,
          },
        },
      },
    },
  },
});

export default theme;
