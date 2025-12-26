'use client';

import React from 'react';
import { Box, Typography, SxProps, Theme } from '@mui/material';
import { motion } from 'framer-motion';
import { pixelColors } from '@/theme';

interface PixelSwitchProps {
    checked: boolean;
    onChange: (checked: boolean) => void;
    label?: string;
    disabled?: boolean;
    size?: 'small' | 'medium' | 'large';
    showStatus?: boolean;
    sx?: SxProps<Theme>;
}

const PixelSwitch: React.FC<PixelSwitchProps> = ({
    checked,
    onChange,
    label,
    disabled = false,
    size = 'medium',
    showStatus = true,
    sx,
}) => {
    const getSizeStyles = () => {
        switch (size) {
            case 'small':
                return {
                    width: 50,
                    height: 24,
                    thumbSize: 16,
                    padding: 4,
                };
            case 'large':
                return {
                    width: 90,
                    height: 40,
                    thumbSize: 32,
                    padding: 4,
                };
            default:
                return {
                    width: 70,
                    height: 32,
                    thumbSize: 24,
                    padding: 4,
                };
        }
    };

    const sizeStyles = getSizeStyles();

    const handleClick = () => {
        if (!disabled) {
            onChange(!checked);
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if ((e.key === 'Enter' || e.key === ' ') && !disabled) {
            e.preventDefault();
            onChange(!checked);
        }
    };

    return (
        <Box
            sx={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 1.5,
                flexShrink: 0,
                ...sx,
            }}
        >
            {/* Switch Track */}
            <Box
                role="switch"
                aria-checked={checked}
                aria-disabled={disabled}
                tabIndex={disabled ? -1 : 0}
                onClick={handleClick}
                onKeyDown={handleKeyDown}
                sx={{
                    position: 'relative',
                    width: sizeStyles.width,
                    height: sizeStyles.height,
                    borderRadius: 1, // Blocky look
                    backgroundColor: checked
                        ? pixelColors.status.online
                        : pixelColors.status.offline,
                    cursor: disabled ? 'not-allowed' : 'pointer',
                    opacity: disabled ? 0.5 : 1,
                    transition: 'background-color 0.2s ease',
                    flexShrink: 0,
                    '&:focus-visible': {
                        outline: `2px solid ${pixelColors.primary.main}`,
                        outlineOffset: '2px',
                    },
                    '&:hover': !disabled ? {
                        opacity: 0.9,
                    } : {},
                    '&::before': { // ON text
                        content: '"ON"',
                        position: 'absolute',
                        left: 8,
                        top: '50%',
                        transform: 'translateY(-50%)',
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: size === 'small' ? '8px' : '10px',
                        color: '#FFFFFF',
                        opacity: checked ? 1 : 0,
                        transition: 'opacity 0.2s',
                        zIndex: 1,
                        pointerEvents: 'none',
                    },
                    '&::after': { // OFF text
                        content: '"OFF"',
                        position: 'absolute',
                        right: 8,
                        top: '50%',
                        transform: 'translateY(-50%)',
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: size === 'small' ? '8px' : '10px',
                        color: '#FFFFFF',
                        opacity: !checked ? 1 : 0,
                        transition: 'opacity 0.2s',
                        zIndex: 1,
                        pointerEvents: 'none',
                    },
                }}
            >
                {/* Thumb */}
                <motion.div
                    animate={{
                        x: checked
                            ? sizeStyles.width - sizeStyles.thumbSize - sizeStyles.padding
                            : sizeStyles.padding,
                    }}
                    transition={{
                        type: 'spring',
                        stiffness: 500,
                        damping: 30,
                    }}
                    style={{
                        position: 'absolute',
                        top: sizeStyles.padding,
                        width: sizeStyles.thumbSize,
                        height: sizeStyles.thumbSize,
                        borderRadius: 4,
                        backgroundColor: '#FFFFFF',
                        boxShadow: '0 2px 4px rgba(0, 0, 0, 0.2)',
                        zIndex: 2,
                    }}
                />
            </Box>

            {/* Label */}
            {label && (
                <Typography
                    onClick={!disabled ? handleClick : undefined}
                    sx={{
                        fontFamily: '"Inter", sans-serif',
                        fontSize: '0.875rem',
                        color: disabled ? pixelColors.text.disabled : pixelColors.text.primary,
                        cursor: disabled ? 'not-allowed' : 'pointer',
                        userSelect: 'none',
                    }}
                >
                    {label}
                </Typography>
            )}
        </Box>
    );
};

export default PixelSwitch;
