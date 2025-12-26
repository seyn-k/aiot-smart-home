'use client';

import React from 'react';
import { Box, Typography, SxProps, Theme } from '@mui/material';
import { motion } from 'framer-motion';
import { pixelColors } from '@/theme';

interface EnergyGaugeProps {
    value: number;
    maxValue: number;
    unit?: string;
    title?: string;
    size?: 'small' | 'medium' | 'large';
    showPercentage?: boolean;
    warningThreshold?: number;
    dangerThreshold?: number;
    sx?: SxProps<Theme>;
}

const EnergyGauge: React.FC<EnergyGaugeProps> = ({
    value,
    maxValue,
    unit = 'kWh',
    title,
    size = 'medium',
    showPercentage = true,
    warningThreshold = 70,
    dangerThreshold = 90,
    sx,
}) => {
    const percentage = Math.min(100, Math.max(0, (value / maxValue) * 100));

    const getSizeStyles = () => {
        switch (size) {
            case 'small':
                return { outerSize: 120, innerSize: 80, strokeWidth: 8 };
            case 'large':
                return { outerSize: 240, innerSize: 180, strokeWidth: 16 };
            default:
                return { outerSize: 180, innerSize: 130, strokeWidth: 12 };
        }
    };

    const getColor = () => {
        if (percentage >= dangerThreshold) return pixelColors.status.offline;
        if (percentage >= warningThreshold) return pixelColors.status.warning;
        return pixelColors.status.online;
    };

    const sizeStyles = getSizeStyles();
    const color = getColor();
    const circumference = 2 * Math.PI * ((sizeStyles.outerSize - sizeStyles.strokeWidth) / 2);
    const offset = circumference - (percentage / 100) * circumference * 0.75; // 270 degree arc

    // Generate tick marks
    const ticks = Array.from({ length: 13 }, (_, i) => i); // 0 to 12 ticks

    return (
        <Box
            sx={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                ...sx,
            }}
        >
            {title && (
                <Typography
                    sx={{
                        fontFamily: '"Press Start 2P", sans-serif',
                        fontSize: size === 'small' ? '0.5rem' : '0.75rem',
                        color: pixelColors.text.secondary,
                        mb: 2,
                        letterSpacing: '0.1em',
                        textTransform: 'uppercase',
                    }}
                >
                    {title}
                </Typography>
            )}

            <Box sx={{ position: 'relative', width: sizeStyles.outerSize, height: sizeStyles.outerSize }}>
                <svg
                    width={sizeStyles.outerSize}
                    height={sizeStyles.outerSize}
                    viewBox={`0 0 ${sizeStyles.outerSize} ${sizeStyles.outerSize}`}
                    style={{ transform: 'rotate(135deg)' }}
                >
                    {/* Background track */}
                    <circle
                        cx={sizeStyles.outerSize / 2}
                        cy={sizeStyles.outerSize / 2}
                        r={(sizeStyles.outerSize - sizeStyles.strokeWidth) / 2}
                        stroke={pixelColors.surface.main}
                        strokeWidth={sizeStyles.strokeWidth}
                        fill="none"
                        strokeDasharray={`${circumference * 0.75} ${circumference}`}
                        strokeLinecap="square"
                    />

                    {/* Animated progress */}
                    <motion.circle
                        cx={sizeStyles.outerSize / 2}
                        cy={sizeStyles.outerSize / 2}
                        r={(sizeStyles.outerSize - sizeStyles.strokeWidth) / 2}
                        stroke={color}
                        strokeWidth={sizeStyles.strokeWidth}
                        fill="none"
                        strokeDasharray={circumference}
                        initial={{ strokeDashoffset: circumference }}
                        animate={{ strokeDashoffset: offset }}
                        transition={{ duration: 1, ease: 'easeOut' }}
                        strokeLinecap="square"
                        style={{
                            filter: `drop-shadow(0 0 8px ${color}80)`,
                        }}
                    />

                    {/* Tick marks */}
                    {ticks.map((_, i) => {
                        const angle = (i / 12) * 270 - 45; // Map to 270 degree arc
                        const rad = (angle * Math.PI) / 180;
                        const r1 = (sizeStyles.outerSize - sizeStyles.strokeWidth) / 2 - 5;
                        const r2 = r1 - (i % 3 === 0 ? 10 : 5);
                        const x1 = sizeStyles.outerSize / 2 + r1 * Math.cos(rad);
                        const y1 = sizeStyles.outerSize / 2 + r1 * Math.sin(rad);
                        const x2 = sizeStyles.outerSize / 2 + r2 * Math.cos(rad);
                        const y2 = sizeStyles.outerSize / 2 + r2 * Math.sin(rad);

                        return (
                            <line
                                key={i}
                                x1={x1}
                                y1={y1}
                                x2={x2}
                                y2={y2}
                                stroke={pixelColors.text.secondary}
                                strokeWidth={i % 3 === 0 ? 2 : 1}
                            />
                        );
                    })}
                </svg>

                {/* Center content */}
                <Box
                    sx={{
                        position: 'absolute',
                        top: '50%',
                        left: '50%',
                        transform: 'translate(-50%, -50%)',
                        textAlign: 'center',
                        width: sizeStyles.innerSize,
                    }}
                >
                    <motion.div
                        initial={{ scale: 0.8, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        transition={{ delay: 0.5, duration: 0.3 }}
                    >
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: size === 'large' ? '2rem' : size === 'small' ? '1rem' : '1.5rem',
                                color: color,
                                textShadow: `0 0 10px ${color}60`,
                                lineHeight: 1,
                            }}
                        >
                            {value.toFixed(1)}
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: size === 'small' ? '0.625rem' : '0.75rem',
                                color: pixelColors.text.secondary,
                                mt: 0.5,
                            }}
                        >
                            {unit}
                        </Typography>
                        {showPercentage && (
                            <Typography
                                sx={{
                                    fontFamily: '"Press Start 2P", sans-serif',
                                    fontSize: size === 'small' ? '0.5rem' : '0.625rem',
                                    color: pixelColors.text.disabled,
                                    mt: 0.5,
                                }}
                            >
                                {percentage.toFixed(0)}%
                            </Typography>
                        )}
                    </motion.div>
                </Box>

                {/* Glow effect */}
                <Box
                    sx={{
                        position: 'absolute',
                        inset: sizeStyles.strokeWidth,
                        borderRadius: '50%',
                        boxShadow: `inset 0 0 20px ${color}20`,
                        pointerEvents: 'none',
                    }}
                />
            </Box>

            {/* Legend */}
            <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                    <Box sx={{ width: 8, height: 8, backgroundColor: pixelColors.status.online }} />
                    <Typography sx={{ fontSize: '0.625rem', color: pixelColors.text.secondary }}>
                        Normal
                    </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                    <Box sx={{ width: 8, height: 8, backgroundColor: pixelColors.status.warning }} />
                    <Typography sx={{ fontSize: '0.625rem', color: pixelColors.text.secondary }}>
                        High
                    </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                    <Box sx={{ width: 8, height: 8, backgroundColor: pixelColors.status.offline }} />
                    <Typography sx={{ fontSize: '0.625rem', color: pixelColors.text.secondary }}>
                        Critical
                    </Typography>
                </Box>
            </Box>
        </Box>
    );
};

export default EnergyGauge;
