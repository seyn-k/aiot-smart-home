'use client';

import React, { useEffect, useState } from 'react';
import { Box, Grid, Typography, ToggleButton, ToggleButtonGroup, Skeleton } from '@mui/material';
import { TrendingUp, TrendingDown, CalendarMonth, AttachMoney } from '@mui/icons-material';
import { motion } from 'framer-motion';
import { DashboardLayout } from '@/components/layout';
import { PixelCard, PixelProgress } from '@/components/ui';
import { PixelLineChart, PixelBarChart } from '@/components/charts';
import { pixelColors } from '@/theme';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { fetchEnergyData, DailyUsage } from '@/store/slices/energySlice';
import type { RootState } from '@/store';

type TimeRange = 'daily' | 'weekly' | 'monthly';

export default function AnalyticsPage() {
    const dispatch = useAppDispatch();
    const { dailyHistory, weeklyHistory, monthlyHistory, isLoading } = useAppSelector(
        (state: RootState) => state.energy
    );
    const [timeRange, setTimeRange] = useState<TimeRange>('daily');

    useEffect(() => {
        dispatch(fetchEnergyData());
    }, [dispatch]);

    const handleTimeRangeChange = (_: React.MouseEvent<HTMLElement>, newRange: TimeRange | null) => {
        if (newRange) setTimeRange(newRange);
    };

    const getChartData = () => {
        switch (timeRange) {
            case 'weekly':
                return weeklyHistory;
            case 'monthly':
                return monthlyHistory;
            default:
                return dailyHistory;
        }
    };

    const chartData: DailyUsage[] = getChartData();

    // Calculate summary stats
    const totalUsage = chartData.reduce((sum, d) => sum + d.usage, 0);
    const totalCost = chartData.reduce((sum, d) => sum + d.cost, 0);
    const avgUsage = totalUsage / chartData.length || 0;
    const maxUsage = Math.max(...chartData.map((d) => d.usage), 0);
    const minUsage = Math.min(...chartData.map((d) => d.usage), 0);

    // Device breakdown mock data
    const deviceBreakdown = [
        { name: 'AC', usage: 42, color: pixelColors.primary.main },
        { name: 'Refrigerator', usage: 22, color: pixelColors.secondary.main },
        { name: 'Lights', usage: 15, color: pixelColors.status.online },
        { name: 'TV', usage: 12, color: pixelColors.status.warning },
        { name: 'Others', usage: 9, color: pixelColors.status.info },
    ];

    // Time of day usage mock data
    const timeOfDayData = [
        { name: '12AM', usage: 1.2 },
        { name: '4AM', usage: 0.8 },
        { name: '8AM', usage: 2.1 },
        { name: '12PM', usage: 2.8 },
        { name: '4PM', usage: 3.5 },
        { name: '8PM', usage: 2.9 },
    ];

    return (
        <DashboardLayout>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3, flexWrap: 'wrap', gap: 2 }}>
                <Box>
                    <Typography
                        sx={{
                            fontFamily: '"Press Start 2P", sans-serif',
                            fontSize: '1.25rem',
                            color: pixelColors.text.primary,
                            mb: 1,
                        }}
                    >
                        ANALYTICS
                    </Typography>
                    <Typography
                        sx={{
                            fontFamily: '"Inter", sans-serif',
                            fontSize: '0.875rem',
                            color: pixelColors.text.secondary,
                        }}
                    >
                        Detailed energy consumption insights
                    </Typography>
                </Box>

                <ToggleButtonGroup
                    value={timeRange}
                    exclusive
                    onChange={handleTimeRangeChange}
                    sx={{
                        '& .MuiToggleButton-root': {
                            px: 2,
                            py: 1,
                            borderRadius: 0,
                            border: `2px solid ${pixelColors.surface.light}`,
                            fontFamily: '"Press Start 2P", sans-serif',
                            fontSize: '0.5rem',
                            color: pixelColors.text.secondary,
                            '&.Mui-selected': {
                                backgroundColor: `${pixelColors.primary.main}20`,
                                borderColor: pixelColors.primary.main,
                                color: pixelColors.primary.main,
                            },
                            '&:hover': {
                                backgroundColor: `${pixelColors.primary.main}10`,
                            },
                        },
                    }}
                >
                    <ToggleButton value="daily">DAILY</ToggleButton>
                    <ToggleButton value="weekly">WEEKLY</ToggleButton>
                    <ToggleButton value="monthly">MONTHLY</ToggleButton>
                </ToggleButtonGroup>
            </Box>

            <Grid container spacing={3}>
                {/* Summary Stats */}
                <Grid item xs={6} md={3}>
                    <PixelCard variant="default" sx={{ height: '100%', minHeight: 100 }}>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.5rem',
                                color: pixelColors.text.disabled,
                                mb: 1,
                            }}
                        >
                            TOTAL USAGE
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '1.25rem',
                                color: pixelColors.primary.main,
                                mb: 0.5,
                            }}
                        >
                            {totalUsage.toFixed(1)}
                        </Typography>
                        <Typography sx={{ fontSize: '0.75rem', color: pixelColors.text.secondary }}>
                            kWh
                        </Typography>
                    </PixelCard>
                </Grid>
                <Grid item xs={6} md={3}>
                    <PixelCard variant="default" sx={{ height: '100%', minHeight: 100 }}>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.5rem',
                                color: pixelColors.text.disabled,
                                mb: 1,
                            }}
                        >
                            TOTAL COST
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '1.25rem',
                                color: pixelColors.accent.yellow,
                                mb: 0.5,
                            }}
                        >
                            ${totalCost.toFixed(2)}
                        </Typography>
                        <Typography sx={{ fontSize: '0.75rem', color: 'transparent' }}>
                            —
                        </Typography>
                    </PixelCard>
                </Grid>
                <Grid item xs={6} md={3}>
                    <PixelCard variant="default" sx={{ height: '100%', minHeight: 100 }}>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.5rem',
                                color: pixelColors.text.disabled,
                                mb: 1,
                            }}
                        >
                            AVERAGE
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '1.25rem',
                                color: pixelColors.secondary.main,
                                mb: 0.5,
                            }}
                        >
                            {avgUsage.toFixed(1)}
                        </Typography>
                        <Typography sx={{ fontSize: '0.75rem', color: pixelColors.text.secondary }}>
                            kWh/day
                        </Typography>
                    </PixelCard>
                </Grid>
                <Grid item xs={6} md={3}>
                    <PixelCard variant="default" sx={{ height: '100%', minHeight: 100 }}>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.5rem',
                                color: pixelColors.text.disabled,
                                mb: 1,
                            }}
                        >
                            PEAK / LOW
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1, mb: 0.5 }}>
                            <Typography
                                sx={{
                                    fontFamily: '"Press Start 2P", sans-serif',
                                    fontSize: '1.25rem',
                                    color: pixelColors.status.offline,
                                }}
                            >
                                {maxUsage.toFixed(1)}
                            </Typography>
                            <Typography sx={{ fontSize: '0.75rem', color: pixelColors.text.secondary }}>/</Typography>
                            <Typography
                                sx={{
                                    fontFamily: '"Press Start 2P", sans-serif',
                                    fontSize: '1.25rem',
                                    color: pixelColors.status.online,
                                }}
                            >
                                {minUsage.toFixed(1)}
                            </Typography>
                        </Box>
                        <Typography sx={{ fontSize: '0.75rem', color: pixelColors.text.secondary }}>
                            kWh
                        </Typography>
                    </PixelCard>
                </Grid>

                {/* Main Usage Chart */}
                <Grid item xs={12} md={8}>
                    <PixelCard variant="default" title="CONSUMPTION HISTORY" sx={{ height: '100%' }}>
                        {isLoading ? (
                            <Skeleton variant="rectangular" height={300} sx={{ borderRadius: 0 }} />
                        ) : (
                            <PixelBarChart
                                data={chartData.map((d) => ({ name: d.date, usage: d.usage, cost: d.cost }))}
                                bars={[
                                    { dataKey: 'usage', color: pixelColors.primary.main, name: 'Usage (kWh)' },
                                ]}
                                height={300}
                            />
                        )}
                    </PixelCard>
                </Grid>

                {/* Device Breakdown */}
                <Grid item xs={12} md={4}>
                    <PixelCard variant="default" title="BY DEVICE" subtitle="Energy distribution" sx={{ height: '100%', minHeight: 380 }}>
                        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
                            {deviceBreakdown.map((device, index) => (
                                <motion.div
                                    key={device.name}
                                    initial={{ opacity: 0, x: -10 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    transition={{ delay: index * 0.1 }}
                                >
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                                        <Typography
                                            sx={{
                                                fontFamily: '"Inter", sans-serif',
                                                fontSize: '0.875rem',
                                                color: pixelColors.text.primary,
                                            }}
                                        >
                                            {device.name}
                                        </Typography>
                                        <Typography
                                            sx={{
                                                fontFamily: '"Press Start 2P", sans-serif',
                                                fontSize: '0.625rem',
                                                color: device.color,
                                            }}
                                        >
                                            {device.usage}%
                                        </Typography>
                                    </Box>
                                    <Box
                                        sx={{
                                            height: 8,
                                            backgroundColor: pixelColors.surface.main,
                                            overflow: 'hidden',
                                        }}
                                    >
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${device.usage}%` }}
                                            transition={{ duration: 0.5, delay: index * 0.1 }}
                                            style={{
                                                height: '100%',
                                                backgroundColor: device.color,
                                            }}
                                        />
                                    </Box>
                                </motion.div>
                            ))}
                        </Box>
                    </PixelCard>
                </Grid>

                {/* Time of Day Chart */}
                <Grid item xs={12} md={6}>
                    <PixelCard variant="default" title="BY TIME OF DAY" subtitle="Peak usage hours">
                        <PixelLineChart
                            data={timeOfDayData}
                            lines={[{ dataKey: 'usage', color: pixelColors.secondary.main, name: 'Avg kW' }]}
                            height={200}
                            areaFill
                        />
                    </PixelCard>
                </Grid>

                {/* Cost Breakdown */}
                <Grid item xs={12} md={6}>
                    <PixelCard variant="default" title="COST ANALYSIS">
                        <PixelBarChart
                            data={chartData.map((d: { date: string; cost: number }) => ({ name: d.date, cost: d.cost }))}
                            bars={[{ dataKey: 'cost', color: pixelColors.accent.yellow, name: 'Cost ($)' }]}
                            height={200}
                        />
                    </PixelCard>
                </Grid>
            </Grid>
        </DashboardLayout>
    );
}
