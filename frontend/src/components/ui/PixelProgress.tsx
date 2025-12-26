'use client';

import React from 'react';
import { Box, Typography, LinearProgress, SxProps, Theme } from '@mui/material';
import { motion } from 'framer-motion';
import { pixelColors } from '@/theme';

interface PixelProgressProps {
    value: number; // 0-100
    label?: string;
    showValue?: boolean;
    variant?: 'default' | 'segmented' | 'gradient';
    color?: 'primary' | 'secondary' | 'success' | 'warning' | 'danger';
    size?: 'small' | 'medium' | 'large';
    animate?: boolean;
    sx?: SxProps<Theme>;
}

const PixelProgress: React.FC<PixelProgressProps> = ({
    value,
    label,
    showValue = true,
    variant = 'default',
    color = 'primary',
    size = 'medium',
    animate = true,
    sx,
}) => {
    const clampedValue = Math.min(100, Math.max(0, value));

    const getColorValue = () => {
        switch (color) {
            case 'primary':
                return pixelColors.primary.main;
            case 'secondary':
                return pixelColors.secondary.main;
            case 'success':
                return pixelColors.status.online;
            case 'warning':
                return pixelColors.status.warning;
            case 'danger':
                return pixelColors.status.offline;
            default:
                return pixelColors.primary.main;
        }
    };

    const getSizeStyles = () => {
        switch (size) {
            case 'small':
                return { height: 8, segments: 10 };
            case 'large':
                return { height: 24, segments: 20 };
            default:
                return { height: 16, segments: 15 };
        }
    };

    const colorValue = getColorValue();
    const sizeStyles = getSizeStyles();

    // Calculate filled segments for segmented variant
    const filledSegments = Math.round((clampedValue / 100) * sizeStyles.segments);

    if (variant === 'segmented') {
        return (
            <Box sx={sx}>
                {label && (
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.625rem',
                                color: pixelColors.text.secondary,
                                letterSpacing: '0.1em',
                                textTransform: 'uppercase',
                            }}
                        >
                            {label}
                        </Typography>
                        {showValue && (
                            <Typography
                                sx={{
                                    fontFamily: '"Press Start 2P", sans-serif',
                                    fontSize: '0.625rem',
                                    color: colorValue,
                                }}
                            >
                                {Math.round(clampedValue)}%
                            </Typography>
                        )}
                    </Box>
                )}
                <Box
                    sx={{
                        display: 'flex',
                        gap: '2px',
                        p: '3px',
                        backgroundColor: pixelColors.surface.dark,
                        border: `2px solid ${pixelColors.surface.light}`,
                    }}
                >
                    {Array.from({ length: sizeStyles.segments }).map((_, index) => (
                        <motion.div
                            key={index}
                            initial={animate ? { scaleY: 0 } : false}
                            animate={{ scaleY: 1 }}
                            transition={{ delay: index * 0.03, duration: 0.2 }}
                            style={{
                                flex: 1,
                                height: sizeStyles.height,
                                backgroundColor: index < filledSegments
                                    ? colorValue
                                    : pixelColors.surface.main,
                                boxShadow: index < filledSegments
                                    ? `0 0 5px ${colorValue}60`
                                    : 'none',
                                transition: 'background-color 0.2s ease',
                            }}
                        />
                    ))}
                </Box>
            </Box>
        );
    }

    return (
        <Box sx={sx}>
            {label && (
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                    <Typography
                        sx={{
                            fontFamily: '"Press Start 2P", sans-serif',
                            fontSize: '0.625rem',
                            color: pixelColors.text.secondary,
                            letterSpacing: '0.1em',
                            textTransform: 'uppercase',
                        }}
                    >
                        {label}
                    </Typography>
                    {showValue && (
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.625rem',
                                color: colorValue,
                            }}
                        >
                            {Math.round(clampedValue)}%
                        </Typography>
                    )}
                </Box>
            )}
            <Box
                sx={{
                    position: 'relative',
                    height: sizeStyles.height,
                    backgroundColor: pixelColors.surface.dark,
                    border: `2px solid ${pixelColors.surface.light}`,
                    overflow: 'hidden',
                }}
            >
                <motion.div
                    initial={animate ? { width: 0 } : false}
                    animate={{ width: `${clampedValue}%` }}
                    transition={{ duration: 0.5, ease: 'easeOut' }}
                    style={{
                        height: '100%',
                        background: variant === 'gradient'
                            ? `linear-gradient(90deg, ${colorValue} 0%, ${pixelColors.secondary.main} 100%)`
                            : colorValue,
                        boxShadow: `0 0 10px ${colorValue}60`,
                    }}
                />

                {/* Scanline overlay */}
                <Box
                    sx={{
                        position: 'absolute',
                        inset: 0,
                        background: `repeating-linear-gradient(
              0deg,
              transparent,
              transparent 2px,
              rgba(0, 0, 0, 0.1) 2px,
              rgba(0, 0, 0, 0.1) 4px
            )`,
                        pointerEvents: 'none',
                    }}
                />

                {/* Animated shine effect */}
                {animate && (
                    <motion.div
                        animate={{
                            x: ['-100%', '200%'],
                        }}
                        transition={{
                            duration: 2,
                            repeat: Infinity,
                            repeatDelay: 3,
                            ease: 'easeInOut',
                        }}
                        style={{
                            position: 'absolute',
                            top: 0,
                            left: 0,
                            width: '30%',
                            height: '100%',
                            background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent)',
                            pointerEvents: 'none',
                        }}
                    />
                )}
            </Box>
        </Box>
    );
};

export default PixelProgress;
