'use client';

import React from 'react';
import {
    Drawer,
    List,
    ListItem,
    ListItemButton,
    ListItemIcon,
    ListItemText,
    Box,
    Typography,
    IconButton,
    Divider,
} from '@mui/material';
import {
    Dashboard,
    Devices,
    AutoMode,
    Analytics,
    Settings,
    Logout,
    ChevronLeft,
    ElectricBolt,
} from '@mui/icons-material';
import { usePathname, useRouter } from 'next/navigation';
import { pixelColors } from '@/theme';

interface SidebarProps {
    open: boolean;
    onClose: () => void;
    isMobile: boolean;
}

interface NavItem {
    label: string;
    icon: React.ReactNode;
    path: string;
}

const navItems: NavItem[] = [
    { label: 'Dashboard', icon: <Dashboard />, path: '/dashboard' },
    { label: 'Devices', icon: <Devices />, path: '/devices' },
    { label: 'Automation', icon: <AutoMode />, path: '/automation' },
    { label: 'Analytics', icon: <Analytics />, path: '/analytics' },
    { label: 'Settings', icon: <Settings />, path: '/settings' },
];

export const DRAWER_WIDTH = 240;

const Sidebar: React.FC<SidebarProps> = ({ open, onClose, isMobile }) => {
    const pathname = usePathname();
    const router = useRouter();

    const handleNavigation = (path: string) => {
        router.push(path);
        if (isMobile) {
            onClose();
        }
    };

    const handleLogout = () => {
        localStorage.removeItem('token');
        router.push('/login');
    };

    const drawerContent = (
        <Box
            sx={{
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                backgroundColor: pixelColors.background.paper,
            }}
        >
            {/* Logo */}
            <Box
                sx={{
                    p: 2.5,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 1.5,
                    borderBottom: `2px solid ${pixelColors.surface.light}`,
                }}
            >
                <Box
                    sx={{
                        width: 40,
                        height: 40,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        backgroundColor: pixelColors.primary.main,
                        boxShadow: `3px 3px 0px ${pixelColors.primary.dark}`,
                    }}
                >
                    <ElectricBolt sx={{ color: '#fff', fontSize: 24 }} />
                </Box>
                <Box>
                    <Typography
                        sx={{
                            fontFamily: '"Press Start 2P", monospace',
                            fontSize: '0.7rem',
                            color: pixelColors.primary.main,
                        }}
                    >
                        AIoT
                    </Typography>
                    <Typography
                        sx={{
                            fontFamily: '"Inter", sans-serif',
                            fontSize: '0.625rem',
                            color: pixelColors.text.secondary,
                            letterSpacing: '0.1em',
                        }}
                    >
                        SMART HOME
                    </Typography>
                </Box>
                {isMobile && (
                    <IconButton
                        onClick={onClose}
                        sx={{
                            ml: 'auto',
                            color: pixelColors.text.secondary,
                            '&:hover': { color: pixelColors.primary.main },
                        }}
                    >
                        <ChevronLeft />
                    </IconButton>
                )}
            </Box>

            {/* Navigation */}
            <List sx={{ flex: 1, px: 1.5, py: 2 }}>
                {navItems.map((item) => {
                    const isActive = pathname === item.path;

                    return (
                        <ListItem key={item.path} disablePadding sx={{ mb: 0.5 }}>
                            <ListItemButton
                                onClick={() => handleNavigation(item.path)}
                                sx={{
                                    borderRadius: 0,
                                    py: 1.5,
                                    px: 2,
                                    position: 'relative',
                                    border: `2px solid ${isActive ? pixelColors.primary.main : 'transparent'}`,
                                    backgroundColor: isActive ? `${pixelColors.primary.main}15` : 'transparent',
                                    boxShadow: isActive ? `3px 3px 0px ${pixelColors.primary.dark}` : 'none',
                                    transition: 'all 0.2s ease',
                                    '&:hover': {
                                        backgroundColor: `${pixelColors.primary.main}10`,
                                        borderColor: pixelColors.primary.light,
                                    },
                                }}
                            >
                                {isActive && (
                                    <Box
                                        sx={{
                                            position: 'absolute',
                                            left: 0,
                                            top: '50%',
                                            transform: 'translateY(-50%)',
                                            width: 4,
                                            height: '60%',
                                            backgroundColor: pixelColors.primary.main,
                                        }}
                                    />
                                )}
                                <ListItemIcon
                                    sx={{
                                        minWidth: 36,
                                        color: isActive ? pixelColors.primary.main : pixelColors.text.secondary,
                                    }}
                                >
                                    {item.icon}
                                </ListItemIcon>
                                <ListItemText
                                    primary={item.label}
                                    primaryTypographyProps={{
                                        sx: {
                                            fontFamily: '"Inter", sans-serif',
                                            fontSize: '0.875rem',
                                            fontWeight: isActive ? 600 : 400,
                                            color: isActive ? pixelColors.primary.main : pixelColors.text.primary,
                                        },
                                    }}
                                />
                            </ListItemButton>
                        </ListItem>
                    );
                })}
            </List>

            {/* Footer with Profile and Logout */}
            <Box sx={{ px: 1.5, pb: 2 }}>
                <Divider sx={{ borderColor: pixelColors.surface.light, mb: 2 }} />

                {/* Profile Section */}
                <Box
                    sx={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 1.5,
                        p: 1.5,
                        mb: 1,
                        backgroundColor: pixelColors.surface.main,
                        border: `2px solid ${pixelColors.surface.light}`,
                        cursor: 'pointer',
                        transition: 'all 0.2s ease',
                        '&:hover': {
                            borderColor: pixelColors.primary.main,
                        },
                    }}
                    onClick={() => handleNavigation('/settings')}
                >
                    <Box
                        sx={{
                            width: 40,
                            height: 40,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            backgroundColor: pixelColors.secondary.main,
                            border: `2px solid ${pixelColors.secondary.dark}`,
                            color: '#fff',
                            fontFamily: '"Press Start 2P", monospace',
                            fontSize: '0.875rem',
                        }}
                    >
                        U
                    </Box>
                    <Box sx={{ flex: 1, minWidth: 0 }}>
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.875rem',
                                fontWeight: 600,
                                color: pixelColors.text.primary,
                                whiteSpace: 'nowrap',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                            }}
                        >
                            Smart Home User
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.75rem',
                                color: pixelColors.text.secondary,
                                whiteSpace: 'nowrap',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                            }}
                        >
                            user@example.com
                        </Typography>
                    </Box>
                </Box>

                {/* Logout Button */}
                <ListItemButton
                    onClick={handleLogout}
                    sx={{
                        borderRadius: 0,
                        py: 1.5,
                        px: 2,
                        border: '2px solid transparent',
                        '&:hover': {
                            backgroundColor: `${pixelColors.status.offline}15`,
                            borderColor: pixelColors.status.offline,
                        },
                    }}
                >
                    <ListItemIcon sx={{ minWidth: 36, color: pixelColors.status.offline }}>
                        <Logout />
                    </ListItemIcon>
                    <ListItemText
                        primary="Logout"
                        primaryTypographyProps={{
                            sx: {
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.875rem',
                                color: pixelColors.text.secondary,
                            },
                        }}
                    />
                </ListItemButton>

                <Typography
                    sx={{
                        mt: 2,
                        textAlign: 'center',
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: '0.5rem',
                        color: pixelColors.text.disabled,
                    }}
                >
                    v1.0.0
                </Typography>
            </Box>
        </Box>
    );

    return (
        <Drawer
            variant={isMobile ? 'temporary' : 'persistent'}
            open={open}
            onClose={onClose}
            ModalProps={{ keepMounted: true }}
            sx={{
                width: open ? DRAWER_WIDTH : 0,
                flexShrink: 0,
                transition: 'width 0.3s ease',
                '& .MuiDrawer-paper': {
                    width: DRAWER_WIDTH,
                    boxSizing: 'border-box',
                    borderRight: `2px solid ${pixelColors.surface.light}`,
                },
            }}
        >
            {drawerContent}
        </Drawer>
    );
};

export default Sidebar;
