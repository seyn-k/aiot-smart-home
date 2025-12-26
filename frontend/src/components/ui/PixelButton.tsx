'use client';

import React from 'react';
import { Button, ButtonProps, CircularProgress, Box } from '@mui/material';
import { motion } from 'framer-motion';
import { pixelColors } from '@/theme';

interface PixelButtonProps extends Omit<ButtonProps, 'variant'> {
    variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
    loading?: boolean;
    pixelIcon?: React.ReactNode;
}

const PixelButton: React.FC<PixelButtonProps> = ({
    children,
    variant = 'primary',
    loading = false,
    pixelIcon,
    disabled,
    sx,
    ...props
}) => {
    const getVariantStyles = () => {
        const baseStyles = {
            position: 'relative' as const,
            fontFamily: '"Inter", sans-serif',
            fontWeight: 600,
            fontSize: '0.875rem',
            letterSpacing: '0.05em',
            textTransform: 'uppercase' as const,
            borderRadius: '4px',
            padding: '12px 24px',
            minHeight: '48px',
            transition: 'all 0.15s ease',
        };

        switch (variant) {
            case 'primary':
                return {
                    ...baseStyles,
                    backgroundColor: pixelColors.primary.main,
                    color: '#FFFFFF',
                    border: `2px solid ${pixelColors.primary.dark}`,
                    boxShadow: `3px 3px 0px ${pixelColors.primary.dark}`,
                    '&:hover': {
                        backgroundColor: pixelColors.primary.light,
                        transform: 'translate(1px, 1px)',
                        boxShadow: `2px 2px 0px ${pixelColors.primary.dark}`,
                    },
                    '&:active': {
                        transform: 'translate(3px, 3px)',
                        boxShadow: 'none',
                    },
                    '&:disabled': {
                        backgroundColor: pixelColors.surface.light,
                        borderColor: pixelColors.surface.main,
                        boxShadow: 'none',
                        color: pixelColors.text.disabled,
                    },
                };
            case 'secondary':
                return {
                    ...baseStyles,
                    backgroundColor: pixelColors.secondary.main,
                    color: '#FFFFFF',
                    border: `2px solid ${pixelColors.secondary.dark}`,
                    boxShadow: `3px 3px 0px ${pixelColors.secondary.dark}`,
                    '&:hover': {
                        backgroundColor: pixelColors.secondary.light,
                        transform: 'translate(1px, 1px)',
                        boxShadow: `2px 2px 0px ${pixelColors.secondary.dark}`,
                    },
                    '&:active': {
                        transform: 'translate(3px, 3px)',
                        boxShadow: 'none',
                    },
                    '&:disabled': {
                        backgroundColor: pixelColors.surface.light,
                        borderColor: pixelColors.surface.main,
                        boxShadow: 'none',
                        color: pixelColors.text.disabled,
                    },
                };
            case 'outline':
                return {
                    ...baseStyles,
                    backgroundColor: 'transparent',
                    color: pixelColors.text.primary,
                    border: `2px solid ${pixelColors.surface.light}`,
                    boxShadow: 'none',
                    '&:hover': {
                        backgroundColor: pixelColors.surface.main,
                        borderColor: pixelColors.primary.main,
                        color: pixelColors.primary.main,
                    },
                    '&:active': {
                        backgroundColor: pixelColors.surface.dark,
                    },
                    '&:disabled': {
                        borderColor: pixelColors.surface.dark,
                        color: pixelColors.text.disabled,
                    },
                };
            case 'ghost':
                return {
                    ...baseStyles,
                    backgroundColor: 'transparent',
                    color: pixelColors.text.primary,
                    border: 'none',
                    boxShadow: 'none',
                    '&:hover': {
                        backgroundColor: pixelColors.surface.main,
                        color: pixelColors.primary.main,
                    },
                    '&:active': {
                        backgroundColor: pixelColors.surface.dark,
                    },
                    '&:disabled': {
                        color: pixelColors.text.disabled,
                    },
                };
            case 'danger':
                return {
                    ...baseStyles,
                    backgroundColor: pixelColors.status.offline,
                    color: '#FFFFFF',
                    border: `2px solid #DC2626`,
                    boxShadow: `3px 3px 0px #DC2626`,
                    '&:hover': {
                        backgroundColor: '#EF4444',
                        transform: 'translate(1px, 1px)',
                        boxShadow: `2px 2px 0px #DC2626`,
                    },
                    '&:active': {
                        transform: 'translate(3px, 3px)',
                        boxShadow: 'none',
                    },
                    '&:disabled': {
                        backgroundColor: pixelColors.surface.light,
                        borderColor: pixelColors.surface.main,
                        boxShadow: 'none',
                        color: pixelColors.text.disabled,
                    },
                };
            default:
                return baseStyles;
        }
    };

    return (
        <motion.div
            whileTap={!disabled && !loading ? { scale: 0.98 } : undefined}
            style={{ display: props.fullWidth ? 'block' : 'inline-block' }}
        >
            <Button
                disabled={disabled || loading}
                sx={{
                    ...getVariantStyles(),
                    ...sx,
                }}
                {...props}
            >
                {loading ? (
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <CircularProgress size={18} sx={{ color: 'inherit' }} />
                        <span>LOADING...</span>
                    </Box>
                ) : (
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        {pixelIcon && <span>{pixelIcon}</span>}
                        {children}
                    </Box>
                )}
            </Button>
        </motion.div>
    );
};

export default PixelButton;
