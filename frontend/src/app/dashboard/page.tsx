'use client';

import React, { useEffect } from 'react';
import { Box, Grid, Typography, Skeleton } from '@mui/material';
import {
    TrendingUp,
    TrendingDown,
    Bolt,
    AttachMoney,
    Lightbulb,
    AutoAwesome,
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { DashboardLayout } from '@/components/layout';
import { PixelCard, PixelProgress } from '@/components/ui';
import { PixelLineChart, PixelBarChart, EnergyGauge } from '@/components/charts';
import { pixelColors } from '@/theme';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { fetchEnergyData } from '@/store/slices/energySlice';
import { fetchDevices } from '@/store/slices/devicesSlice';

export default function DashboardPage() {
    const dispatch = useAppDispatch();
    const {
        currentUsage,
        dailyUsage,
        monthlyUsage,
        monthlyCost,
        savings,
        realTimeData,
        dailyHistory,
        isLoading: energyLoading
    } = useAppSelector((state) => state.energy);

    const { devices, isLoading: devicesLoading } = useAppSelector((state) => state.devices);

    useEffect(() => {
        dispatch(fetchEnergyData());
        dispatch(fetchDevices());
    }, [dispatch]);

    const activeDevices = devices.filter((d) => d.isOn).length;
    const totalDevices = devices.length;

    const aiInsights = [
        {
            icon: <Lightbulb />,
            title: 'Peak Usage Alert',
            description: 'Usage is 15% higher than usual today',
            type: 'warning',
        },
        {
            icon: <AutoAwesome />,
            title: 'AI Suggestion',
            description: 'Turn off AC 30 mins earlier to save 8%',
            type: 'info',
        },
    ];

    const StatCard = ({
        title,
        value,
        unit,
        icon,
        trend,
        trendValue,
        color = pixelColors.primary.main
    }: {
        title: string;
        value: string | number;
        unit: string;
        icon: React.ReactNode;
        trend?: 'up' | 'down';
        trendValue?: string;
        color?: string;
    }) => (
        <PixelCard variant="default" sx={{ height: '100%', minHeight: 120 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', height: '100%' }}>
                <Box sx={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', height: '100%', minHeight: 80 }}>
                    <Box>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", monospace',
                                fontSize: '0.5rem',
                                color: pixelColors.text.secondary,
                                letterSpacing: '0.1em',
                                mb: 1,
                            }}
                        >
                            {title}
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 0.5 }}>
                            <Typography
                                sx={{
                                    fontFamily: '"Press Start 2P", monospace',
                                    fontSize: '1.5rem',
                                    color: color,
                                }}
                            >
                                {typeof value === 'number' ? value.toFixed(1) : value}
                            </Typography>
                            <Typography
                                sx={{
                                    fontFamily: '"Inter", sans-serif',
                                    fontSize: '0.75rem',
                                    color: pixelColors.text.secondary,
                                }}
                            >
                                {unit}
                            </Typography>
                        </Box>
                    </Box>
                    {/* Always reserve space for trend indicator */}
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5, mt: 1, minHeight: 20 }}>
                        {trend && trendValue ? (
                            <>
                                {trend === 'up' ? (
                                    <TrendingUp sx={{ fontSize: 14, color: pixelColors.status.offline }} />
                                ) : (
                                    <TrendingDown sx={{ fontSize: 14, color: pixelColors.status.online }} />
                                )}
                                <Typography
                                    sx={{
                                        fontSize: '0.75rem',
                                        color: trend === 'up' ? pixelColors.status.offline : pixelColors.status.online,
                                    }}
                                >
                                    {trendValue}
                                </Typography>
                            </>
                        ) : (
                            <Typography sx={{ fontSize: '0.75rem', color: 'transparent' }}>—</Typography>
                        )}
                    </Box>
                </Box>
                <Box
                    sx={{
                        width: 40,
                        height: 40,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        backgroundColor: `${color}20`,
                        border: `2px solid ${color}`,
                        color: color,
                        flexShrink: 0,
                    }}
                >
                    {icon}
                </Box>
            </Box>
        </PixelCard>
    );

    return (
        <DashboardLayout>
            <Box sx={{ mb: 3 }}>
                <Typography
                    sx={{
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: '1.25rem',
                        color: pixelColors.text.primary,
                        mb: 1,
                    }}
                >
                    DASHBOARD
                </Typography>
                <Typography
                    sx={{
                        fontFamily: '"Inter", sans-serif',
                        fontSize: '0.875rem',
                        color: pixelColors.text.secondary,
                    }}
                >
                    Welcome back! Here's your energy overview.
                </Typography>
            </Box>

            <Grid container spacing={3}>
                {/* Stats Row */}
                <Grid item xs={12} sm={6} md={3}>
                    {energyLoading ? (
                        <Skeleton variant="rectangular" height={120} sx={{ borderRadius: 0 }} />
                    ) : (
                        <StatCard
                            title="CURRENT USAGE"
                            value={currentUsage}
                            unit="kW"
                            icon={<Bolt />}
                            trend="up"
                            trendValue="+12%"
                        />
                    )}
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                    {energyLoading ? (
                        <Skeleton variant="rectangular" height={120} sx={{ borderRadius: 0 }} />
                    ) : (
                        <StatCard
                            title="TODAY"
                            value={dailyUsage}
                            unit="kWh"
                            icon={<Bolt />}
                            trend="down"
                            trendValue="-5%"
                            color={pixelColors.status.online}
                        />
                    )}
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                    {energyLoading ? (
                        <Skeleton variant="rectangular" height={120} sx={{ borderRadius: 0 }} />
                    ) : (
                        <StatCard
                            title="THIS MONTH"
                            value={monthlyUsage}
                            unit="kWh"
                            icon={<Bolt />}
                            color={pixelColors.secondary.main}
                        />
                    )}
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                    {energyLoading ? (
                        <Skeleton variant="rectangular" height={120} sx={{ borderRadius: 0 }} />
                    ) : (
                        <StatCard
                            title="COST"
                            value={`$${monthlyCost.toFixed(0)}`}
                            unit=""
                            icon={<AttachMoney />}
                            trend="down"
                            trendValue={`${savings.toFixed(0)}% saved`}
                            color={pixelColors.accent.yellow}
                        />
                    )}
                </Grid>

                {/* Energy Gauge & Quick Stats */}
                <Grid item xs={12} md={4}>
                    <PixelCard variant="gradient" title="REAL-TIME USAGE" sx={{ height: '100%' }}>
                        {energyLoading ? (
                            <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
                                <Skeleton variant="circular" width={180} height={180} />
                            </Box>
                        ) : (
                            <Box sx={{ display: 'flex', justifyContent: 'center', py: 2 }}>
                                <EnergyGauge
                                    value={currentUsage}
                                    maxValue={5}
                                    unit="kW"
                                    showPercentage={false}
                                />
                            </Box>
                        )}
                        <Box sx={{ mt: 2 }}>
                            <PixelProgress
                                label="Daily Limit"
                                value={(dailyUsage / 30) * 100}
                                variant="segmented"
                                color="primary"
                            />
                        </Box>
                    </PixelCard>
                </Grid>

                {/* Daily Usage Chart */}
                <Grid item xs={12} md={8}>
                    <PixelCard variant="default" title="DAILY USAGE" subtitle="Last 7 days">
                        {energyLoading ? (
                            <Skeleton variant="rectangular" height={280} sx={{ borderRadius: 0 }} />
                        ) : (
                            <PixelBarChart
                                data={dailyHistory.map((d) => ({ name: d.date, usage: d.usage }))}
                                bars={[{ dataKey: 'usage', color: pixelColors.primary.main, name: 'Usage (kWh)' }]}
                                height={280}
                            />
                        )}
                    </PixelCard>
                </Grid>

                {/* Real-time Chart */}
                <Grid item xs={12} md={8}>
                    <PixelCard variant="default" title="24-HOUR TREND" subtitle="Real-time power consumption">
                        {energyLoading ? (
                            <Skeleton variant="rectangular" height={250} sx={{ borderRadius: 0 }} />
                        ) : (
                            <PixelLineChart
                                data={realTimeData.map((d) => ({ name: d.time, power: d.usage }))}
                                lines={[{ dataKey: 'power', color: pixelColors.primary.main, name: 'Power (kW)' }]}
                                height={250}
                                areaFill
                            />
                        )}
                    </PixelCard>
                </Grid>

                {/* Device Status & AI Insights */}
                <Grid item xs={12} md={4}>
                    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
                        <PixelCard variant="default" title="DEVICES">
                            {devicesLoading ? (
                                <Skeleton variant="rectangular" height={80} sx={{ borderRadius: 0 }} />
                            ) : (
                                <Box>
                                    <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1, mb: 2 }}>
                                        <Typography
                                            sx={{
                                                fontFamily: '"Press Start 2P", monospace',
                                                fontSize: '1.75rem',
                                                color: pixelColors.status.online,
                                            }}
                                        >
                                            {activeDevices}
                                        </Typography>
                                        <Typography
                                            sx={{
                                                fontFamily: '"Inter", sans-serif',
                                                fontSize: '1rem',
                                                color: pixelColors.text.secondary,
                                            }}
                                        >
                                            / {totalDevices} Active
                                        </Typography>
                                    </Box>
                                    <PixelProgress
                                        value={(activeDevices / totalDevices) * 100}
                                        color="success"
                                        showValue={false}
                                    />
                                </Box>
                            )}
                        </PixelCard>

                        <PixelCard variant="default" title="AI INSIGHTS">
                            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                                {aiInsights.map((insight, index) => (
                                    <motion.div
                                        key={index}
                                        initial={{ opacity: 0, x: -10 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        transition={{ delay: index * 0.1 }}
                                    >
                                        <Box
                                            sx={{
                                                display: 'flex',
                                                gap: 1.5,
                                                p: 1.5,
                                                backgroundColor: pixelColors.surface.main,
                                                border: `1px solid ${pixelColors.surface.light}`,
                                            }}
                                        >
                                            <Box
                                                sx={{
                                                    color: insight.type === 'warning'
                                                        ? pixelColors.status.warning
                                                        : pixelColors.status.info,
                                                }}
                                            >
                                                {insight.icon}
                                            </Box>
                                            <Box>
                                                <Typography
                                                    sx={{
                                                        fontFamily: '"Inter", sans-serif',
                                                        fontSize: '0.875rem',
                                                        fontWeight: 600,
                                                        color: pixelColors.text.primary,
                                                        mb: 0.25,
                                                    }}
                                                >
                                                    {insight.title}
                                                </Typography>
                                                <Typography
                                                    sx={{
                                                        fontFamily: '"Inter", sans-serif',
                                                        fontSize: '0.75rem',
                                                        color: pixelColors.text.secondary,
                                                    }}
                                                >
                                                    {insight.description}
                                                </Typography>
                                            </Box>
                                        </Box>
                                    </motion.div>
                                ))}
                            </Box>
                        </PixelCard>
                    </Box>
                </Grid>
            </Grid>
        </DashboardLayout>
    );
}
