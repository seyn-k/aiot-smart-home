'use client';

import React, { useState } from 'react';
import {
    AppBar,
    Toolbar,
    IconButton,
    Typography,
    Box,
    Badge,
    Menu,
    MenuItem,
    Chip,
} from '@mui/material';
import {
    Menu as MenuIcon,
    Notifications,
} from '@mui/icons-material';
import { pixelColors } from '@/theme';

interface HeaderProps {
    onMenuClick: () => void;
}

const Header: React.FC<HeaderProps> = ({ onMenuClick }) => {
    const [notifAnchorEl, setNotifAnchorEl] = useState<null | HTMLElement>(null);
    const [notifications, setNotifications] = useState([
        { id: 1, text: 'High energy usage detected', time: '2 minutes ago', read: false },
        { id: 2, text: 'AC turned off automatically', time: '15 minutes ago', read: false },
        { id: 3, text: 'Weekly report available', time: '1 hour ago', read: false },
    ]);

    const unreadCount = notifications.filter(n => !n.read).length;

    const handleNotifOpen = (event: React.MouseEvent<HTMLElement>) => {
        setNotifAnchorEl(event.currentTarget);
    };

    const handleNotifClose = () => {
        setNotifAnchorEl(null);
    };

    const handleMarkAllRead = () => {
        setNotifications(prev => prev.map(n => ({ ...n, read: true })));
        handleNotifClose();
    };

    return (
        <AppBar
            position="fixed"
            sx={{
                backgroundColor: pixelColors.background.paper,
                borderBottom: `2px solid ${pixelColors.surface.light}`,
                boxShadow: 'none',
                zIndex: (theme) => theme.zIndex.drawer + 1,
            }}
        >
            <Toolbar>
                <IconButton
                    edge="start"
                    color="inherit"
                    onClick={onMenuClick}
                    sx={{
                        mr: 2,
                        color: pixelColors.text.secondary,
                        '&:hover': { color: pixelColors.primary.main },
                    }}
                >
                    <MenuIcon />
                </IconButton>

                {/* Status indicator */}
                <Chip
                    label="ONLINE"
                    size="small"
                    sx={{
                        height: 24,
                        borderRadius: 0,
                        backgroundColor: `${pixelColors.status.online}20`,
                        color: pixelColors.status.online,
                        border: `1px solid ${pixelColors.status.online}`,
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: '0.5rem',
                        '& .MuiChip-label': { px: 1.5 },
                    }}
                />

                <Box sx={{ flexGrow: 1 }} />

                {/* Notifications */}
                <IconButton
                    onClick={handleNotifOpen}
                    sx={{
                        color: pixelColors.text.secondary,
                        '&:hover': { color: pixelColors.primary.main },
                    }}
                >
                    <Badge badgeContent={unreadCount} color="error" max={99} sx={{ '& .MuiBadge-badge': { fontFamily: '"Press Start 2P"', fontSize: '0.5rem', borderRadius: 0 } }}>
                        <Notifications />
                    </Badge>
                </IconButton>

                {/* Notifications Menu */}
                <Menu
                    anchorEl={notifAnchorEl}
                    open={Boolean(notifAnchorEl)}
                    onClose={handleNotifClose}
                    PaperProps={{
                        sx: {
                            borderRadius: 0,
                            border: `2px solid ${pixelColors.surface.light}`,
                            boxShadow: `4px 4px 0px ${pixelColors.surface.dark}`,
                            mt: 1,
                            minWidth: 320,
                            backgroundColor: pixelColors.background.paper,
                        },
                    }}
                >
                    <Box sx={{
                        p: 2,
                        borderBottom: `2px solid ${pixelColors.surface.light}`,
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        backgroundColor: pixelColors.surface.main,
                    }}>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", monospace',
                                fontSize: '0.625rem',
                                color: pixelColors.text.primary,
                            }}
                        >
                            NOTIFICATIONS
                        </Typography>
                        {unreadCount > 0 && (
                            <Box
                                component="button"
                                onClick={handleMarkAllRead}
                                sx={{
                                    background: 'none',
                                    border: 'none',
                                    cursor: 'pointer',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: 0.5,
                                    color: pixelColors.primary.main,
                                    transition: 'color 0.2s',
                                    '&:hover': {
                                        color: pixelColors.primary.light,
                                    },
                                }}
                            >
                                <Typography
                                    sx={{
                                        fontFamily: '"Press Start 2P", monospace',
                                        fontSize: '0.5rem',
                                        textDecoration: 'none',
                                    }}
                                >
                                    MARK READ
                                </Typography>
                            </Box>
                        )}
                    </Box>
                    <Box sx={{ maxHeight: 300, overflow: 'auto' }}>
                        {notifications.length === 0 ? (
                            <Box sx={{ p: 3, textAlign: 'center' }}>
                                <Typography variant="caption" color="text.secondary">
                                    No notifications
                                </Typography>
                            </Box>
                        ) : (
                            notifications.map((notification) => (
                                <MenuItem
                                    key={notification.id}
                                    onClick={handleNotifClose}
                                    sx={{
                                        borderBottom: `1px solid ${pixelColors.surface.light}`,
                                        opacity: notification.read ? 0.6 : 1,
                                        backgroundColor: notification.read ? 'transparent' : `${pixelColors.primary.main}10`,
                                        '&:hover': {
                                            backgroundColor: `${pixelColors.primary.main}20`,
                                        }
                                    }}
                                >
                                    <Box>
                                        <Typography
                                            variant="body2"
                                            fontWeight={notification.read ? 400 : 700}
                                            sx={{
                                                fontFamily: '"Inter", sans-serif',
                                                color: pixelColors.text.primary,
                                                mb: 0.5
                                            }}
                                        >
                                            {notification.text}
                                        </Typography>
                                        <Typography
                                            variant="caption"
                                            sx={{
                                                fontFamily: '"Inter", sans-serif',
                                                color: pixelColors.text.secondary
                                            }}
                                        >
                                            {notification.time}
                                        </Typography>
                                    </Box>
                                </MenuItem>
                            ))
                        )}
                    </Box>
                </Menu>
            </Toolbar>
        </AppBar>
    );
};

export default Header;
