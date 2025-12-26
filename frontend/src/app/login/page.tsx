'use client';

import React, { useState } from 'react';
import { Box, Typography, Link as MuiLink, Alert } from '@mui/material';
import { ElectricBolt, Email, Lock } from '@mui/icons-material';
import { motion } from 'framer-motion';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { PixelCard, PixelButton, PixelInput } from '@/components/ui';
import { pixelColors } from '@/theme';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { login, clearError } from '@/store/slices/authSlice';

export default function LoginPage() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const dispatch = useAppDispatch();
    const router = useRouter();
    const { isLoading, error } = useAppSelector((state) => state.auth);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!email || !password) return;

        const result = await dispatch(login({ email, password }));
        if (login.fulfilled.match(result)) {
            router.push('/dashboard');
        }
    };

    return (
        <Box
            sx={{
                minHeight: '100vh',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: pixelColors.background.default,
                backgroundImage: `
          linear-gradient(rgba(42, 157, 143, 0.03) 1px, transparent 1px),
          linear-gradient(90deg, rgba(42, 157, 143, 0.03) 1px, transparent 1px)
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
                    variant="default"
                    sx={{
                        width: '100%',
                        maxWidth: 400,
                        p: 1,
                    }}
                >
                    {/* Logo */}
                    <Box
                        sx={{
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            mb: 4,
                        }}
                    >
                        <Box
                            sx={{
                                width: 64,
                                height: 64,
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                backgroundColor: pixelColors.primary.main,
                                boxShadow: `4px 4px 0px ${pixelColors.primary.dark}`,
                                mb: 2,
                            }}
                        >
                            <ElectricBolt sx={{ fontSize: 36, color: '#fff' }} />
                        </Box>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", monospace',
                                fontSize: '1.25rem',
                                color: pixelColors.primary.main,
                            }}
                        >
                            AIoT
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.75rem',
                                color: pixelColors.text.secondary,
                                letterSpacing: '0.15em',
                                mt: 0.5,
                            }}
                        >
                            SMART HOME
                        </Typography>
                    </Box>

                    {/* Title */}
                    <Typography
                        sx={{
                            fontFamily: '"Press Start 2P", monospace',
                            fontSize: '0.75rem',
                            color: pixelColors.text.primary,
                            textAlign: 'center',
                            mb: 3,
                        }}
                    >
                        WELCOME BACK
                    </Typography>

                    {/* Error Alert */}
                    {error && (
                        <Alert
                            severity="error"
                            onClose={() => dispatch(clearError())}
                            sx={{
                                mb: 3,
                                borderRadius: 0,
                                border: `2px solid ${pixelColors.status.offline}`,
                                backgroundColor: `${pixelColors.status.offline}15`,
                            }}
                        >
                            {error}
                        </Alert>
                    )}

                    {/* Form */}
                    <Box component="form" onSubmit={handleSubmit}>
                        <Box sx={{ mb: 2.5 }}>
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

                        <Box sx={{ mb: 3 }}>
                            <PixelInput
                                pixelLabel="PASSWORD"
                                type="password"
                                placeholder="Enter your password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                icon={<Lock />}
                                showPasswordToggle
                                required
                            />
                        </Box>

                        <PixelButton
                            type="submit"
                            variant="primary"
                            fullWidth
                            loading={isLoading}
                            sx={{ mb: 2 }}
                        >
                            LOGIN
                        </PixelButton>

                        <PixelButton
                            variant="outline"
                            fullWidth
                            onClick={() => {
                                setEmail('demo@example.com');
                                setPassword('demo123');
                            }}
                        >
                            DEMO MODE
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
                            {"Don't have an account? "}
                            <Link href="/signup" passHref legacyBehavior>
                                <MuiLink
                                    sx={{
                                        color: pixelColors.primary.main,
                                        textDecoration: 'none',
                                        fontWeight: 600,
                                        '&:hover': {
                                            textDecoration: 'underline',
                                        },
                                    }}
                                >
                                    Sign Up
                                </MuiLink>
                            </Link>
                        </Typography>
                    </Box>
                </PixelCard>

                <Typography
                    sx={{
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: '0.5rem',
                        color: pixelColors.text.disabled,
                        textAlign: 'center',
                        mt: 3,
                    }}
                >
                    v1.0.0
                </Typography>
            </motion.div>
        </Box>
    );
}
