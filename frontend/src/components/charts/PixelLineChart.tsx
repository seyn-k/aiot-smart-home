'use client';

import React from 'react';
import {
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    ResponsiveContainer,
    Area,
    AreaChart,
} from 'recharts';
import { Box, Paper, Typography, SxProps, Theme } from '@mui/material';
import { pixelColors } from '@/theme';

interface DataPoint {
    name: string;
    [key: string]: string | number;
}

interface PixelLineChartProps {
    data: DataPoint[];
    lines: {
        dataKey: string;
        color?: string;
        name?: string;
        strokeWidth?: number;
    }[];
    title?: string;
    subtitle?: string;
    xAxisKey?: string;
    showGrid?: boolean;
    showLegend?: boolean;
    height?: number;
    areaFill?: boolean;
    sx?: SxProps<Theme>;
}

const PixelLineChart: React.FC<PixelLineChartProps> = ({
    data,
    lines,
    title,
    subtitle,
    xAxisKey = 'name',
    showGrid = true,
    showLegend = true,
    height = 300,
    areaFill = false,
    sx,
}) => {
    // Custom tooltip component
    const CustomTooltip = ({ active, payload, label }: any) => {
        if (!active || !payload) return null;

        return (
            <Paper
                sx={{
                    p: 1.5,
                    backgroundColor: pixelColors.background.paper,
                    border: `2px solid ${pixelColors.primary.main}`,
                    borderRadius: 0,
                    boxShadow: `4px 4px 0px ${pixelColors.primary.main}40`,
                }}
            >
                <Typography
                    sx={{
                        fontFamily: '"Press Start 2P", sans-serif',
                        fontSize: '0.625rem',
                        color: pixelColors.primary.main,
                        mb: 1,
                    }}
                >
                    {label}
                </Typography>
                {payload.map((entry: any, index: number) => (
                    <Box key={index} sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                        <Box
                            sx={{
                                width: 8,
                                height: 8,
                                backgroundColor: entry.color,
                                boxShadow: `0 0 5px ${entry.color}`,
                            }}
                        />
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.75rem',
                                color: pixelColors.text.primary,
                            }}
                        >
                            {entry.name}: <strong>{entry.value}</strong>
                        </Typography>
                    </Box>
                ))}
            </Paper>
        );
    };

    // Custom legend component
    const CustomLegend = ({ payload }: any) => {
        if (!payload) return null;

        return (
            <Box sx={{ display: 'flex', justifyContent: 'center', gap: 3, mt: 2 }}>
                {payload.map((entry: any, index: number) => (
                    <Box key={index} sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Box
                            sx={{
                                width: 12,
                                height: 4,
                                backgroundColor: entry.color,
                                boxShadow: `0 0 5px ${entry.color}80`,
                            }}
                        />
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.75rem',
                                color: pixelColors.text.secondary,
                            }}
                        >
                            {entry.value}
                        </Typography>
                    </Box>
                ))}
            </Box>
        );
    };

    const ChartComponent = areaFill ? AreaChart : LineChart;

    return (
        <Box sx={sx}>
            {(title || subtitle) && (
                <Box sx={{ mb: 2 }}>
                    {title && (
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.875rem',
                                color: pixelColors.text.primary,
                            }}
                        >
                            {title}
                        </Typography>
                    )}
                    {subtitle && (
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.75rem',
                                color: pixelColors.text.secondary,
                                mt: 0.5,
                            }}
                        >
                            {subtitle}
                        </Typography>
                    )}
                </Box>
            )}

            <ResponsiveContainer width="100%" height={height}>
                <ChartComponent data={data}>
                    {showGrid && (
                        <CartesianGrid
                            strokeDasharray="4 4"
                            stroke={pixelColors.surface.light}
                            strokeOpacity={0.5}
                        />
                    )}
                    <XAxis
                        dataKey={xAxisKey}
                        tick={{
                            fill: pixelColors.text.secondary,
                            fontSize: 10,
                            fontFamily: '"Inter", sans-serif',
                        }}
                        tickLine={{ stroke: pixelColors.surface.light }}
                        axisLine={{ stroke: pixelColors.surface.light }}
                    />
                    <YAxis
                        tick={{
                            fill: pixelColors.text.secondary,
                            fontSize: 10,
                            fontFamily: '"Inter", sans-serif',
                        }}
                        tickLine={{ stroke: pixelColors.surface.light }}
                        axisLine={{ stroke: pixelColors.surface.light }}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    {showLegend && <Legend content={<CustomLegend />} />}

                    {lines.map((line, index) => (
                        areaFill ? (
                            <Area
                                key={line.dataKey}
                                type="monotone"
                                dataKey={line.dataKey}
                                name={line.name || line.dataKey}
                                stroke={line.color || pixelColors.primary.main}
                                fill={`${line.color || pixelColors.primary.main}30`}
                                strokeWidth={line.strokeWidth || 2}
                                dot={{
                                    fill: line.color || pixelColors.primary.main,
                                    strokeWidth: 0,
                                    r: 4,
                                }}
                                activeDot={{
                                    fill: line.color || pixelColors.primary.main,
                                    stroke: pixelColors.background.paper,
                                    strokeWidth: 2,
                                    r: 6,
                                }}
                            />
                        ) : (
                            <Line
                                key={line.dataKey}
                                type="monotone"
                                dataKey={line.dataKey}
                                name={line.name || line.dataKey}
                                stroke={line.color || pixelColors.primary.main}
                                strokeWidth={line.strokeWidth || 2}
                                dot={{
                                    fill: line.color || pixelColors.primary.main,
                                    strokeWidth: 0,
                                    r: 4,
                                }}
                                activeDot={{
                                    fill: line.color || pixelColors.primary.main,
                                    stroke: pixelColors.background.paper,
                                    strokeWidth: 2,
                                    r: 6,
                                }}
                            />
                        )
                    ))}
                </ChartComponent>
            </ResponsiveContainer>
        </Box>
    );
};

export default PixelLineChart;
