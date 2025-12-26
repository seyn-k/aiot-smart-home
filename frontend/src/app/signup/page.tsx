'use client';

import React, { useState } from 'react';
import { Box, Typography, Link as MuiLink, Alert } from '@mui/material';
import { ElectricBolt, Email, Lock, Person } from '@mui/icons-material';
import { motion } from 'framer-motion';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { PixelCard, PixelButton, PixelInput } from '@/components/ui';
import { pixelColors } from '@/theme';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { signup, clearError } from '@/store/slices/authSlice';

export default function SignupPage() {
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [validationError, setValidationError] = useState('');
    const dispatch = useAppDispatch();
    const router = useRouter();
    const { isLoading, error } = useAppSelector((state) => state.auth);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setValidationError('');

        if (!name || !email || !password || !confirmPassword) {
            setValidationError('All fields are required');
            return;
        }

        if (password !== confirmPassword) {
            setValidationError('Passwords do not match');
            return;
        }

        if (password.length < 6) {
            setValidationError('Password must be at least 6 characters');
            return;
        }

        const result = await dispatch(signup({ email, password, name }));
        if (signup.fulfilled.match(result)) {
            router.push('/dashboard');
        }
    };

    const displayError = validationError || error;

    return (
        <Box
            sx={{
                minHeight: '100vh',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: pixelColors.background.default,
                backgroundImage: `
          linear-gradient(rgba(0, 245, 212, 0.02) 1px, transparent 1px),
          linear-gradient(90deg, rgba(0, 245, 212, 0.02) 1px, transparent 1px)
        `,
                backgroundSize: '20px 20px',
                p: 2,
            }}
        >
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5 }}
            >
                <PixelCard
                    variant="glow"
                    glowColor={pixelColors.secondary.main}
                    sx={{
                        width: '100%',
                        maxWidth: 420,
                        p: 2,
                    }}
                >
                    {/* Logo */}
                    <Box
                        sx={{
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            mb: 3,
                        }}
                    >
                        <Box
                            sx={{
                                width: 56,
                                height: 56,
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                backgroundColor: pixelColors.secondary.main,
                                boxShadow: `4px 4px 0px ${pixelColors.secondary.dark}`,
                                mb: 2,
                            }}
                        >
                            <ElectricBolt sx={{ fontSize: 32, color: '#FFFFFF' }} />
                        </Box>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '1rem',
                                color: pixelColors.secondary.main,
                                textShadow: `0 0 15px ${pixelColors.secondary.main}60`,
                            }}
                        >
                            JOIN AIOT
                        </Typography>
                    </Box>

                    {/* Title */}
                    <Typography
                        sx={{
                            fontFamily: '"Press Start 2P", sans-serif',
                            fontSize: '0.75rem',
                            color: pixelColors.text.primary,
                            textAlign: 'center',
                            mb: 3,
                        }}
                    >
                        CREATE ACCOUNT
                    </Typography>

                    {/* Error Alert */}
                    {displayError && (
                        <Alert
                            severity="error"
                            onClose={() => {
                                setValidationError('');
                                dispatch(clearError());
                            }}
                            sx={{
                                mb: 3,
                                borderRadius: 0,
                                border: `2px solid ${pixelColors.status.offline}`,
                                backgroundColor: `${pixelColors.status.offline}15`,
                                '& .MuiAlert-message': {
                                    fontFamily: '"Inter", sans-serif',
                                },
                            }}
                        >
                            {displayError}
                        </Alert>
                    )}

                    {/* Form */}
                    <Box component="form" onSubmit={handleSubmit}>
                        <Box sx={{ mb: 2 }}>
                            <PixelInput
                                pixelLabel="NAME"
                                placeholder="Enter your name"
                                value={name}
                                onChange={(e) => setName(e.target.value)}
                                icon={<Person />}
                                required
                            />
                        </Box>

                        <Box sx={{ mb: 2 }}>
                            <PixelInput
                                pixelLabel="EMAIL"
                                type="email"
                                placeholder="Enter your email"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                icon={<Email />}
                                required
                            />
                        </Box>

                        <Box sx={{ mb: 2 }}>
                            <PixelInput
                                pixelLabel="PASSWORD"
                                type="password"
                                placeholder="Create a password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                icon={<Lock />}
                                showPasswordToggle
                                required
                            />
                        </Box>

                        <Box sx={{ mb: 3 }}>
                            <PixelInput
                                pixelLabel="CONFIRM PASSWORD"
                                type="password"
                                placeholder="Confirm your password"
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                icon={<Lock />}
                                showPasswordToggle
                                required
                                errorText={
                                    confirmPassword && password !== confirmPassword
                                        ? 'Passwords do not match'
                                        : undefined
                                }
                            />
                        </Box>

                        <PixelButton
                            type="submit"
                            variant="secondary"
                            fullWidth
                            loading={isLoading}
                        >
                            CREATE ACCOUNT
                        </PixelButton>
                    </Box>

                    {/* Footer */}
                    <Box sx={{ mt: 4, textAlign: 'center' }}>
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.875rem',
                                color: pixelColors.text.secondary,
                            }}
                        >
                            {'Already have an account? '}
                            <Link href="/login" passHref legacyBehavior>
                                <MuiLink
                                    sx={{
                                        color: pixelColors.secondary.main,
                                        textDecoration: 'none',
                                        fontWeight: 600,
                                        '&:hover': {
                                            textDecoration: 'underline',
                                        },
                                    }}
                                >
                                    Login
                                </MuiLink>
                            </Link>
                        </Typography>
                    </Box>
                </PixelCard>
            </motion.div>
        </Box>
    );
}
