'use client';

import React, { useState, useEffect } from 'react';
import { Box, useMediaQuery, useTheme, ThemeProvider, CssBaseline } from '@mui/material';
import Sidebar, { DRAWER_WIDTH } from './Sidebar';
import Header from './Header';
import { darkTheme } from '@/theme';

interface DashboardLayoutProps {
    children: React.ReactNode;
}

const DashboardLayout: React.FC<DashboardLayoutProps> = ({ children }) => {
    const [sidebarOpen, setSidebarOpen] = useState(true);
    const [mounted, setMounted] = useState(false);

    const theme = useTheme();
    const isMobile = useMediaQuery(theme.breakpoints.down('md'), { noSsr: true });

    useEffect(() => {
        setMounted(true);
        // On mobile, start with sidebar closed
        if (isMobile) {
            setSidebarOpen(false);
        }
    }, [isMobile]);

    const handleMenuClick = () => {
        setSidebarOpen(!sidebarOpen);
    };

    const handleCloseSidebar = () => {
        setSidebarOpen(false);
    };

    // Prevent hydration mismatch
    if (!mounted) {
        return null;
    }

    return (
        <ThemeProvider theme={darkTheme}>
            <CssBaseline />
            <Box sx={{ display: 'flex', minHeight: '100vh' }}>
                {/* Sidebar */}
                <Sidebar
                    open={sidebarOpen}
                    onClose={handleCloseSidebar}
                    isMobile={isMobile}
                />

                {/* Main Content */}
                <Box
                    component="main"
                    sx={{
                        flexGrow: 1,
                        display: 'flex',
                        flexDirection: 'column',
                        minHeight: '100vh',
                        width: '100%',
                        transition: 'all 0.3s ease',
                    }}
                >
                    {/* Header */}
                    <Header onMenuClick={handleMenuClick} />

                    {/* Page Content */}
                    <Box
                        sx={{
                            flexGrow: 1,
                            p: 3,
                            mt: '64px', // Height of the header
                            backgroundColor: 'background.default',
                        }}
                    >
                        {children}
                    </Box>
                </Box>
            </Box>
        </ThemeProvider>
    );
};

export default DashboardLayout;
