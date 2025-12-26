'use client';

import React, { useState } from 'react';
import {
    Box,
    Grid,
    Typography,
    Tabs,
    Tab,
    Avatar,
    Divider,
    List,
    ListItem,
    ListItemIcon,
    ListItemText,
    ListItemSecondaryAction,
    Switch,
} from '@mui/material';
import {
    Person,
    Notifications,
    Security,
    Email,
    DevicesOther,
    BatteryChargingFull,
    Warning,
    VpnKey,
    Fingerprint,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { DashboardLayout } from '@/components/layout';
import { PixelCard, PixelButton, PixelInput, PixelSwitch } from '@/components/ui';
import { pixelColors } from '@/theme';

interface TabPanelProps {
    children?: React.ReactNode;
    index: number;
    value: number;
}

function TabPanel({ children, value, index }: TabPanelProps) {
    return (
        <div role="tabpanel" hidden={value !== index}>
            {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
        </div>
    );
}

export default function SettingsPage() {
    const [tabValue, setTabValue] = useState(0);
    const [notifications, setNotifications] = useState({
        email: true,
        push: true,
        deviceAlerts: true,
        energyAlerts: true,
        weeklyReport: false,
    });

    const handleTabChange = (_: React.SyntheticEvent, newValue: number) => {
        setTabValue(newValue);
    };

    return (
        <DashboardLayout>
            <Box sx={{ mb: 3 }}>
                <Typography
                    sx={{
                        fontFamily: '"Press Start 2P", sans-serif',
                        fontSize: '1.25rem',
                        color: pixelColors.text.primary,
                        mb: 1,
                    }}
                >
                    SETTINGS
                </Typography>
                <Typography
                    sx={{
                        fontFamily: '"Inter", sans-serif',
                        fontSize: '0.875rem',
                        color: pixelColors.text.secondary,
                    }}
                >
                    Manage your account and preferences
                </Typography>
            </Box>

            <Grid container spacing={3} sx={{ alignItems: 'stretch' }}>
                <Grid item xs={12} md={3}>
                    <PixelCard variant="default" sx={{ height: '100%' }}>
                        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
                            <Avatar
                                sx={{
                                    width: 80,
                                    height: 80,
                                    borderRadius: 0,
                                    backgroundColor: pixelColors.secondary.main,
                                    fontFamily: '"Press Start 2P", sans-serif',
                                    fontSize: '2rem',
                                    border: `4px solid ${pixelColors.secondary.dark}`,
                                    boxShadow: `4px 4px 0px ${pixelColors.secondary.dark}`,
                                }}
                            >
                                U
                            </Avatar>
                            <Typography
                                sx={{
                                    fontFamily: '"Inter", sans-serif',
                                    fontSize: '1rem',
                                    fontWeight: 600,
                                    color: pixelColors.text.primary,
                                    mt: 2,
                                }}
                            >
                                Smart Home User
                            </Typography>
                            <Typography
                                sx={{
                                    fontFamily: '"Inter", sans-serif',
                                    fontSize: '0.75rem',
                                    color: pixelColors.text.secondary,
                                }}
                            >
                                user@example.com
                            </Typography>
                        </Box>

                        <Tabs
                            orientation="vertical"
                            value={tabValue}
                            onChange={handleTabChange}
                            sx={{
                                '& .MuiTab-root': {
                                    alignItems: 'flex-start',
                                    textAlign: 'left',
                                    minHeight: 48,
                                    px: 2,
                                    borderRadius: 0,
                                    border: '2px solid transparent',
                                    fontFamily: '"Inter", sans-serif',
                                    fontSize: '0.875rem',
                                    color: pixelColors.text.secondary,
                                    textTransform: 'none',
                                    '&.Mui-selected': {
                                        backgroundColor: `${pixelColors.primary.main}15`,
                                        borderColor: pixelColors.primary.main,
                                        color: pixelColors.primary.main,
                                    },
                                },
                                '& .MuiTabs-indicator': {
                                    display: 'none',
                                },
                            }}
                        >
                            <Tab icon={<Person />} iconPosition="start" label="Profile" />
                            <Tab icon={<Notifications />} iconPosition="start" label="Notifications" />
                            <Tab icon={<Security />} iconPosition="start" label="Security" />
                        </Tabs>
                    </PixelCard>
                </Grid>

                <Grid item xs={12} md={9}>
                    <AnimatePresence mode="wait">
                        <motion.div
                            key={tabValue}
                            initial={{ opacity: 0, x: 20 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0, x: -20 }}
                            transition={{ duration: 0.2 }}
                        >
                            {/* Profile Tab */}
                            <TabPanel value={tabValue} index={0}>
                                <PixelCard variant="default" title="PROFILE SETTINGS" sx={{ minHeight: 280 }}>
                                    <Grid container spacing={3}>
                                        <Grid item xs={12} md={6}>
                                            <PixelInput
                                                pixelLabel="FULL NAME"
                                                defaultValue="Smart Home User"
                                                placeholder="Enter your name"
                                            />
                                        </Grid>
                                        <Grid item xs={12} md={6}>
                                            <PixelInput
                                                pixelLabel="EMAIL"
                                                type="email"
                                                defaultValue="user@example.com"
                                                placeholder="Enter your email"
                                            />
                                        </Grid>
                                        <Grid item xs={12} md={6}>
                                            <PixelInput
                                                pixelLabel="PHONE"
                                                type="tel"
                                                placeholder="Enter your phone number"
                                            />
                                        </Grid>
                                        <Grid item xs={12} md={6}>
                                            <PixelInput
                                                pixelLabel="LOCATION"
                                                placeholder="Enter your location"
                                                defaultValue="San Francisco, CA"
                                            />
                                        </Grid>
                                        <Grid item xs={12}>
                                            <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
                                                <PixelButton variant="primary" onClick={() => alert('Profile changes saved!')}>SAVE CHANGES</PixelButton>
                                                <PixelButton variant="ghost" onClick={() => setTabValue(0)}>CANCEL</PixelButton>
                                            </Box>
                                        </Grid>
                                    </Grid>
                                </PixelCard>
                            </TabPanel>

                            {/* Notifications Tab */}
                            <TabPanel value={tabValue} index={1}>
                                <PixelCard variant="default" title="NOTIFICATIONS">
                                    <List disablePadding>
                                        <ListItem sx={{ px: 0 }}>
                                            <ListItemIcon>
                                                <Email sx={{ color: pixelColors.text.secondary }} />
                                            </ListItemIcon>
                                            <ListItemText
                                                primary="Email Notifications"
                                                secondary="Receive updates via email"
                                                primaryTypographyProps={{ fontFamily: '"Inter", sans-serif' }}
                                                secondaryTypographyProps={{ fontSize: '0.75rem' }}
                                            />
                                            <ListItemSecondaryAction>
                                                <PixelSwitch
                                                    checked={notifications.email}
                                                    onChange={(checked) =>
                                                        setNotifications({ ...notifications, email: checked })
                                                    }
                                                    size="small"
                                                />
                                            </ListItemSecondaryAction>
                                        </ListItem>
                                        <Divider sx={{ borderColor: pixelColors.surface.light }} />
                                        <ListItem sx={{ px: 0 }}>
                                            <ListItemIcon>
                                                <DevicesOther sx={{ color: pixelColors.text.secondary }} />
                                            </ListItemIcon>
                                            <ListItemText
                                                primary="Device Alerts"
                                                secondary="Get notified when devices go offline"
                                                primaryTypographyProps={{ fontFamily: '"Inter", sans-serif' }}
                                                secondaryTypographyProps={{ fontSize: '0.75rem' }}
                                            />
                                            <ListItemSecondaryAction>
                                                <PixelSwitch
                                                    checked={notifications.deviceAlerts}
                                                    onChange={(checked) =>
                                                        setNotifications({ ...notifications, deviceAlerts: checked })
                                                    }
                                                    size="small"
                                                />
                                            </ListItemSecondaryAction>
                                        </ListItem>
                                        <Divider sx={{ borderColor: pixelColors.surface.light }} />
                                        <ListItem sx={{ px: 0 }}>
                                            <ListItemIcon>
                                                <BatteryChargingFull sx={{ color: pixelColors.text.secondary }} />
                                            </ListItemIcon>
                                            <ListItemText
                                                primary="Energy Alerts"
                                                secondary="Alerts for high energy consumption"
                                                primaryTypographyProps={{ fontFamily: '"Inter", sans-serif' }}
                                                secondaryTypographyProps={{ fontSize: '0.75rem' }}
                                            />
                                            <ListItemSecondaryAction>
                                                <PixelSwitch
                                                    checked={notifications.energyAlerts}
                                                    onChange={(checked) =>
                                                        setNotifications({ ...notifications, energyAlerts: checked })
                                                    }
                                                    size="small"
                                                />
                                            </ListItemSecondaryAction>
                                        </ListItem>
                                        <Divider sx={{ borderColor: pixelColors.surface.light }} />
                                        <ListItem sx={{ px: 0 }}>
                                            <ListItemIcon>
                                                <Warning sx={{ color: pixelColors.text.secondary }} />
                                            </ListItemIcon>
                                            <ListItemText
                                                primary="Weekly Energy Report"
                                                secondary="Receive weekly usage summary"
                                                primaryTypographyProps={{ fontFamily: '"Inter", sans-serif' }}
                                                secondaryTypographyProps={{ fontSize: '0.75rem' }}
                                            />
                                            <ListItemSecondaryAction>
                                                <PixelSwitch
                                                    checked={notifications.weeklyReport}
                                                    onChange={(checked) =>
                                                        setNotifications({ ...notifications, weeklyReport: checked })
                                                    }
                                                    size="small"
                                                />
                                            </ListItemSecondaryAction>
                                        </ListItem>
                                    </List>
                                </PixelCard>
                            </TabPanel>

                            {/* Security Tab */}
                            <TabPanel value={tabValue} index={2}>
                                <PixelCard variant="default" title="SECURITY">
                                    <Box sx={{ mb: 4 }}>
                                        <Typography
                                            sx={{
                                                fontFamily: '"Press Start 2P", sans-serif',
                                                fontSize: '0.625rem',
                                                color: pixelColors.text.secondary,
                                                mb: 2,
                                            }}
                                        >
                                            CHANGE PASSWORD
                                        </Typography>
                                        <Grid container spacing={2}>
                                            <Grid item xs={12}>
                                                <PixelInput
                                                    pixelLabel="CURRENT PASSWORD"
                                                    type="password"
                                                    placeholder="Enter current password"
                                                    showPasswordToggle
                                                />
                                            </Grid>
                                            <Grid item xs={12} md={6}>
                                                <PixelInput
                                                    pixelLabel="NEW PASSWORD"
                                                    type="password"
                                                    placeholder="Enter new password"
                                                    showPasswordToggle
                                                />
                                            </Grid>
                                            <Grid item xs={12} md={6}>
                                                <PixelInput
                                                    pixelLabel="CONFIRM PASSWORD"
                                                    type="password"
                                                    placeholder="Confirm new password"
                                                    showPasswordToggle
                                                />
                                            </Grid>
                                            <Grid item xs={12}>
                                                <PixelButton variant="primary" onClick={() => alert('Password updated!')}>UPDATE PASSWORD</PixelButton>
                                            </Grid>
                                        </Grid>
                                    </Box>

                                    <Divider sx={{ borderColor: pixelColors.surface.light, my: 3 }} />

                                    <Box>
                                        <Typography
                                            sx={{
                                                fontFamily: '"Press Start 2P", sans-serif',
                                                fontSize: '0.625rem',
                                                color: pixelColors.text.secondary,
                                                mb: 2,
                                            }}
                                        >
                                            TWO-FACTOR AUTHENTICATION
                                        </Typography>
                                        <Box
                                            sx={{
                                                p: 2,
                                                backgroundColor: pixelColors.surface.dark,
                                                border: `1px solid ${pixelColors.surface.light}`,
                                                display: 'flex',
                                                justifyContent: 'space-between',
                                                alignItems: 'center',
                                            }}
                                        >
                                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                                                <Fingerprint sx={{ color: pixelColors.secondary.main }} />
                                                <Box>
                                                    <Typography sx={{ fontWeight: 600 }}>2FA Disabled</Typography>
                                                    <Typography sx={{ fontSize: '0.75rem', color: pixelColors.text.secondary }}>
                                                        Add an extra layer of security
                                                    </Typography>
                                                </Box>
                                            </Box>
                                            <PixelButton variant="outline" onClick={() => alert('2FA setup would open here')}>ENABLE</PixelButton>
                                        </Box>
                                    </Box>
                                </PixelCard>
                            </TabPanel>
                        </motion.div>
                    </AnimatePresence>
                </Grid>
            </Grid>
        </DashboardLayout>
    );
}
