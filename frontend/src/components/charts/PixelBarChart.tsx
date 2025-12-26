'use client';

import React from 'react';
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    ResponsiveContainer,
    Cell,
} from 'recharts';
import { Box, Paper, Typography, SxProps, Theme } from '@mui/material';
import { pixelColors } from '@/theme';

interface DataPoint {
    name: string;
    [key: string]: string | number;
}

interface PixelBarChartProps {
    data: DataPoint[];
    bars: {
        dataKey: string;
        color?: string;
        name?: string;
        stackId?: string;
    }[];
    title?: string;
    subtitle?: string;
    xAxisKey?: string;
    showGrid?: boolean;
    showLegend?: boolean;
    height?: number;
    barSize?: number;
    colorByValue?: boolean;
    sx?: SxProps<Theme>;
}

const PixelBarChart: React.FC<PixelBarChartProps> = ({
    data,
    bars,
    title,
    subtitle,
    xAxisKey = 'name',
    showGrid = true,
    showLegend = true,
    height = 300,
    barSize = 32,
    colorByValue = false,
    sx,
}) => {
    // Get color based on value
    const getColorByValue = (value: number, max: number) => {
        const percentage = value / max;
        if (percentage > 0.75) return pixelColors.status.offline;
        if (percentage > 0.5) return pixelColors.status.warning;
        return pixelColors.status.online;
    };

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
                                backgroundColor: entry.fill || entry.color,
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
                                height: 12,
                                backgroundColor: entry.color,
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

    // Custom bar shape for pixel effect
    const PixelBar = (props: any) => {
        const { x, y, width, height, fill } = props;

        return (
            <g>
                {/* Main bar */}
                <rect
                    x={x}
                    y={y}
                    width={width}
                    height={height}
                    fill={fill}
                    style={{
                        filter: `drop-shadow(2px 2px 0px ${fill}60)`,
                    }}
                />
                {/* Scanline effect */}
                <defs>
                    <pattern
                        id="scanlines"
                        patternUnits="userSpaceOnUse"
                        width="4"
                        height="4"
                    >
                        <line
                            x1="0"
                            y1="0"
                            x2="4"
                            y2="0"
                            stroke="rgba(0,0,0,0.1)"
                            strokeWidth="2"
                        />
                    </pattern>
                </defs>
                <rect
                    x={x}
                    y={y}
                    width={width}
                    height={height}
                    fill="url(#scanlines)"
                />
                {/* Highlight */}
                <rect
                    x={x}
                    y={y}
                    width={width * 0.3}
                    height={height}
                    fill="rgba(255,255,255,0.1)"
                />
            </g>
        );
    };

    // Calculate max value for color scaling
    const maxValue = Math.max(
        ...data.flatMap((d) => bars.map((b) => Number(d[b.dataKey]) || 0))
    );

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
                <BarChart data={data} barSize={barSize}>
                    {showGrid && (
                        <CartesianGrid
                            strokeDasharray="4 4"
                            stroke={pixelColors.surface.light}
                            strokeOpacity={0.5}
                            vertical={false}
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
                    <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(0, 245, 212, 0.1)' }} />
                    {showLegend && <Legend content={<CustomLegend />} />}

                    {bars.map((bar) => (
                        <Bar
                            key={bar.dataKey}
                            dataKey={bar.dataKey}
                            name={bar.name || bar.dataKey}
                            fill={bar.color || pixelColors.primary.main}
                            stackId={bar.stackId}
                            shape={<PixelBar />}
                            radius={0}
                        >
                            {colorByValue && data.map((entry, index) => (
                                <Cell
                                    key={`cell-${index}`}
                                    fill={getColorByValue(Number(entry[bar.dataKey]) || 0, maxValue)}
                                />
                            ))}
                        </Bar>
                    ))}
                </BarChart>
            </ResponsiveContainer>
        </Box>
    );
};

export default PixelBarChart;
