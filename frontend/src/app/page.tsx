'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Box, CircularProgress, Typography } from '@mui/material';
import { pixelColors } from '@/theme';

export default function Home() {
    const router = useRouter();

    useEffect(() => {
        // Check for auth token and redirect
        const token = localStorage.getItem('token');
        if (token) {
            router.push('/dashboard');
        } else {
            router.push('/login');
        }
    }, [router]);

    return (
        <Box
            sx={{
                minHeight: '100vh',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: pixelColors.background.default,
                backgroundImage: `
          linear-gradient(rgba(0, 245, 212, 0.02) 1px, transparent 1px),
          linear-gradient(90deg, rgba(0, 245, 212, 0.02) 1px, transparent 1px)
        `,
                backgroundSize: '20px 20px',
            }}
        >
            <Box
                sx={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: 3,
                }}
            >
                {/* Logo */}
                <Box
                    sx={{
                        width: 80,
                        height: 80,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        backgroundColor: pixelColors.primary.main,
                        boxShadow: `8px 8px 0px ${pixelColors.primary.dark}`,
                        animation: 'pulse-glow 2s ease-in-out infinite',
                    }}
                >
                    <Typography
                        sx={{
                            fontFamily: '"Press Start 2P", sans-serif',
                            fontSize: '2rem',
                            color: pixelColors.background.default,
                        }}
                    >
                        ⚡
                    </Typography>
                </Box>

                <Typography
                    sx={{
                        fontFamily: '"Press Start 2P", sans-serif',
                        fontSize: '1.5rem',
                        color: pixelColors.primary.main,
                        textShadow: `0 0 20px ${pixelColors.primary.main}60`,
                    }}
                >
                    AIoT
                </Typography>

                <Typography
                    sx={{
                        fontFamily: '"Inter", sans-serif',
                        fontSize: '0.875rem',
                        color: pixelColors.text.secondary,
                        letterSpacing: '0.2em',
                    }}
                >
                    SMART HOME
                </Typography>

                <CircularProgress
                    size={24}
                    sx={{
                        color: pixelColors.primary.main,
                        mt: 2,
                    }}
                />

                <Typography
                    sx={{
                        fontFamily: '"Press Start 2P", sans-serif',
                        fontSize: '0.5rem',
                        color: pixelColors.text.disabled,
                        mt: 1,
                    }}
                >
                    LOADING...
                </Typography>
            </Box>
        </Box>
    );
}
