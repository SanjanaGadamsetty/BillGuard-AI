import React from 'react';
import { Card, CardContent, Box, Typography, Chip } from '@mui/material';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import TrendingDownIcon from '@mui/icons-material/TrendingDown';

function KpiCard({ icon, title, value, subtitle, trend, color = '#2878D0' }) {
  return (
    <Card sx={{ height: '100%', transition: 'transform 0.15s', '&:hover': { transform: 'translateY(-2px)' } }}>
      <CardContent sx={{ p: 2.5 }}>
        <Box sx={{ display: 'flex', alignItems: 'flex-start', mb: 1.5 }}>
          <Box
            sx={{
              width: 40,
              height: 40,
              borderRadius: 2,
              bgcolor: `${color}1a`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              mr: 1.5,
              flexShrink: 0,
              color: color,
            }}
          >
            {icon}
          </Box>
          <Typography
            variant="caption"
            color="text.secondary"
            sx={{ pt: 0.5, flex: 1, fontWeight: 500 }}
          >
            {title}
          </Typography>
        </Box>
        <Typography
          variant="h4"
          component="div"
          fontWeight={700}
          sx={{ color: 'text.primary', mb: 0.5, fontSize: '1.5rem', lineHeight: 1.2 }}
        >
          {value}
        </Typography>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mt: 0.5 }}>
          {subtitle && (
            <Typography variant="caption" color="text.secondary">
              {subtitle}
            </Typography>
          )}
          {trend && (
            <Chip
              icon={
                trend.direction === 'up' ? (
                  <TrendingUpIcon sx={{ fontSize: '14px !important' }} />
                ) : (
                  <TrendingDownIcon sx={{ fontSize: '14px !important' }} />
                )
              }
              label={trend.value}
              size="small"
              sx={{
                height: 20,
                fontSize: '0.7rem',
                bgcolor: trend.direction === 'up' ? '#e8f5e9' : '#fdecea',
                color: trend.direction === 'up' ? '#259B72' : '#DC5555',
                '& .MuiChip-icon': {
                  color: trend.direction === 'up' ? '#259B72' : '#DC5555',
                  ml: '4px',
                },
              }}
            />
          )}
        </Box>
      </CardContent>
    </Card>
  );
}

export default KpiCard;
