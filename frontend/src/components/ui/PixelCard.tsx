'use client';

import React from 'react';
import { Card, CardContent, CardHeader, Typography, Box, SxProps, Theme } from '@mui/material';
import { motion } from 'framer-motion';
import { pixelColors } from '@/theme';

interface PixelCardProps {
    children: React.ReactNode;
    title?: string;
    subtitle?: string;
    variant?: 'default' | 'outlined' | 'gradient' | 'glow';
    glowColor?: string;
    hoverable?: boolean;
    actions?: React.ReactNode;
    sx?: SxProps<Theme>;
}

const PixelCard: React.FC<PixelCardProps> = ({
    children,
    title,
    subtitle,
    variant = 'default',
    glowColor,
    hoverable = false,
    actions,
    sx,
}) => {
    const getVariantStyles = (): SxProps<Theme> => {
        switch (variant) {
            case 'glow':
                return {
                    backgroundColor: pixelColors.background.paper,
                    border: `2px solid ${glowColor || pixelColors.primary.main}`,
                    boxShadow: `4px 4px 0px ${glowColor || pixelColors.primary.main}40, 0 0 20px ${glowColor || pixelColors.primary.main}30`,
                };
            case 'gradient':
                return {
                    background: `linear-gradient(135deg, ${pixelColors.background.paper} 0%, ${pixelColors.surface.main} 100%)`,
                    border: `2px solid ${pixelColors.primary.main}`,
                    boxShadow: `4px 4px 0px ${pixelColors.primary.dark}`,
                };
            case 'outlined':
                return {
                    backgroundColor: 'transparent',
                    border: `2px solid ${pixelColors.surface.light}`,
                    boxShadow: 'none',
                };
            default:
                return {
                    backgroundColor: pixelColors.background.paper,
                    border: `2px solid ${pixelColors.surface.light}`,
                    boxShadow: `4px 4px 0px ${pixelColors.surface.dark}`,
                };
        }
    };

    const hoverStyles: SxProps<Theme> = hoverable
        ? {
            transition: 'all 0.2s ease',
            cursor: 'pointer',
            '&:hover': {
                transform: 'translate(-2px, -2px)',
                boxShadow: `6px 6px 0px ${pixelColors.surface.dark}`,
            },
        }
        : {};

    return (
        <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
            style={{ height: '100%' }}
        >
            <Card
                sx={[
                    {
                        borderRadius: 0,
                        height: '100%',
                        display: 'flex',
                        flexDirection: 'column',
                    },
                    getVariantStyles() as object,
                    hoverStyles as object,
                    ...(Array.isArray(sx) ? sx : [sx]),
                ]}
            >
                {(title || actions) && (
                    <CardHeader
                        title={
                            title && (
                                <Typography
                                    sx={{
                                        fontFamily: '"Press Start 2P", monospace',
                                        fontSize: '0.75rem',
                                        color: pixelColors.text.primary,
                                    }}
                                >
                                    {title}
                                </Typography>
                            )
                        }
                        subheader={
                            subtitle && (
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
                            )
                        }
                        action={actions}
                        sx={{
                            borderBottom: `1px solid ${pixelColors.surface.light}`,
                            pb: 1.5,
                        }}
                    />
                )}
                <CardContent sx={{ p: 2, '&:last-child': { pb: 2 }, flexGrow: 1 }}>
                    {children}
                </CardContent>
            </Card>
        </motion.div>
    );
};

export default PixelCard;
