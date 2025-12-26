'use client';

import React, { useState } from 'react';
import { TextField, TextFieldProps, Box, Typography, InputAdornment, IconButton } from '@mui/material';
import { Visibility, VisibilityOff } from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { pixelColors } from '@/theme';

interface PixelInputProps extends Omit<TextFieldProps, 'variant'> {
    pixelLabel?: string;
    showPasswordToggle?: boolean;
    glowOnFocus?: boolean;
    errorText?: string;
    successText?: string;
    icon?: React.ReactNode;
}

const PixelInput: React.FC<PixelInputProps> = ({
    pixelLabel,
    showPasswordToggle = false,
    glowOnFocus = true,
    errorText,
    successText,
    icon,
    type,
    sx,
    ...props
}) => {
    const [showPassword, setShowPassword] = useState(false);
    const [isFocused, setIsFocused] = useState(false);

    const handleTogglePassword = () => {
        setShowPassword(!showPassword);
    };

    const inputType = showPasswordToggle
        ? (showPassword ? 'text' : 'password')
        : type;

    const hasError = Boolean(errorText || props.error);
    const hasSuccess = Boolean(successText);

    const getBorderColor = () => {
        if (hasError) return pixelColors.status.offline;
        if (hasSuccess) return pixelColors.status.online;
        if (isFocused) return pixelColors.primary.main;
        return pixelColors.surface.light;
    };

    return (
        <Box sx={{ position: 'relative', width: '100%' }}>
            {pixelLabel && (
                <motion.div
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.2 }}
                >
                    <Typography
                        component="label"
                        sx={{
                            display: 'block',
                            fontFamily: '"Press Start 2P", sans-serif',
                            fontSize: '0.625rem',
                            color: hasError
                                ? pixelColors.status.offline
                                : hasSuccess
                                    ? pixelColors.status.online
                                    : pixelColors.text.secondary,
                            mb: 1,
                            letterSpacing: '0.1em',
                            textTransform: 'uppercase',
                        }}
                    >
                        {pixelLabel}
                    </Typography>
                </motion.div>
            )}

            <Box sx={{ position: 'relative' }}>
                {/* Corner decorations */}
                <Box
                    sx={{
                        position: 'absolute',
                        top: -2,
                        left: -2,
                        width: '8px',
                        height: '8px',
                        borderTop: `2px solid ${getBorderColor()}`,
                        borderLeft: `2px solid ${getBorderColor()}`,
                        zIndex: 2,
                        transition: 'border-color 0.2s ease',
                    }}
                />
                <Box
                    sx={{
                        position: 'absolute',
                        top: -2,
                        right: -2,
                        width: '8px',
                        height: '8px',
                        borderTop: `2px solid ${getBorderColor()}`,
                        borderRight: `2px solid ${getBorderColor()}`,
                        zIndex: 2,
                        transition: 'border-color 0.2s ease',
                    }}
                />
                <Box
                    sx={{
                        position: 'absolute',
                        bottom: -2,
                        left: -2,
                        width: '8px',
                        height: '8px',
                        borderBottom: `2px solid ${getBorderColor()}`,
                        borderLeft: `2px solid ${getBorderColor()}`,
                        zIndex: 2,
                        transition: 'border-color 0.2s ease',
                    }}
                />
                <Box
                    sx={{
                        position: 'absolute',
                        bottom: -2,
                        right: -2,
                        width: '8px',
                        height: '8px',
                        borderBottom: `2px solid ${getBorderColor()}`,
                        borderRight: `2px solid ${getBorderColor()}`,
                        zIndex: 2,
                        transition: 'border-color 0.2s ease',
                    }}
                />

                <TextField
                    type={inputType}
                    variant="outlined"
                    fullWidth
                    onFocus={() => setIsFocused(true)}
                    onBlur={() => setIsFocused(false)}
                    error={hasError}
                    InputProps={{
                        startAdornment: icon ? (
                            <InputAdornment position="start">
                                <Box sx={{ color: getBorderColor(), transition: 'color 0.2s ease' }}>
                                    {icon}
                                </Box>
                            </InputAdornment>
                        ) : undefined,
                        endAdornment: showPasswordToggle ? (
                            <InputAdornment position="end">
                                <IconButton
                                    onClick={handleTogglePassword}
                                    edge="end"
                                    sx={{
                                        color: pixelColors.text.secondary,
                                        '&:hover': {
                                            color: pixelColors.primary.main,
                                        },
                                    }}
                                >
                                    {showPassword ? <VisibilityOff /> : <Visibility />}
                                </IconButton>
                            </InputAdornment>
                        ) : undefined,
                    }}
                    sx={{
                        '& .MuiOutlinedInput-root': {
                            borderRadius: 0,
                            backgroundColor: pixelColors.background.paper,
                            fontFamily: '"Inter", sans-serif',
                            fontSize: '1rem',
                            transition: 'all 0.2s ease',
                            '& fieldset': {
                                borderWidth: '2px',
                                borderColor: getBorderColor(),
                                transition: 'all 0.2s ease',
                            },
                            '&:hover fieldset': {
                                borderColor: hasError
                                    ? pixelColors.status.offline
                                    : pixelColors.primary.main,
                            },
                            '&.Mui-focused fieldset': {
                                borderColor: hasError
                                    ? pixelColors.status.offline
                                    : pixelColors.primary.main,
                                ...(glowOnFocus && !hasError && {
                                    boxShadow: `0 0 10px ${pixelColors.primary.main}40, 0 0 20px ${pixelColors.primary.main}20`,
                                }),
                            },
                            '& input': {
                                color: pixelColors.text.primary,
                                padding: '14px 16px',
                                '&::placeholder': {
                                    color: pixelColors.text.disabled,
                                    opacity: 1,
                                },
                            },
                        },
                        '& .MuiInputLabel-root': {
                            display: 'none',
                        },
                        ...sx,
                    }}
                    {...props}
                />
            </Box>

            {/* Error/Success message */}
            <AnimatePresence mode="wait">
                {(errorText || successText) && (
                    <motion.div
                        initial={{ opacity: 0, y: -5 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -5 }}
                        transition={{ duration: 0.2 }}
                    >
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.75rem',
                                color: hasError ? pixelColors.status.offline : pixelColors.status.online,
                                mt: 0.5,
                                display: 'flex',
                                alignItems: 'center',
                                gap: 0.5,
                            }}
                        >
                            <span style={{ fontSize: '0.5rem' }}>►</span>
                            {errorText || successText}
                        </Typography>
                    </motion.div>
                )}
            </AnimatePresence>
        </Box>
    );
};

export default PixelInput;
