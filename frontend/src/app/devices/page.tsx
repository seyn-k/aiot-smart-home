'use client';

import React, { useEffect, useState } from 'react';
import {
    Box,
    Grid,
    Typography,
    IconButton,
    Chip,
    Dialog,
    DialogTitle,
    DialogContent,
    DialogActions,
    TextField,
    MenuItem,
    Skeleton,
} from '@mui/material';
import {
    Add,
    Delete,
    Lightbulb,
    AcUnit,
    Tv,
    Kitchen,
    LocalLaundryService,
    Thermostat,
    DevicesOther,
    Air,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { DashboardLayout } from '@/components/layout';
import { PixelCard, PixelButton, PixelSwitch, PixelInput } from '@/components/ui';
import { pixelColors } from '@/theme';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { fetchDevices, toggleDevice, addDevice, removeDevice, toggleAutomation, Device } from '@/store/slices/devicesSlice';

const deviceTypeIcons: Record<string, React.ReactNode> = {
    light: <Lightbulb />,
    ac: <AcUnit />,
    fan: <Air />,
    tv: <Tv />,
    refrigerator: <Kitchen />,
    washer: <LocalLaundryService />,
    heater: <Thermostat />,
    other: <DevicesOther />,
};

const deviceTypes = [
    { value: 'light', label: 'Light' },
    { value: 'ac', label: 'Air Conditioner' },
    { value: 'fan', label: 'Fan' },
    { value: 'tv', label: 'Television' },
    { value: 'refrigerator', label: 'Refrigerator' },
    { value: 'washer', label: 'Washing Machine' },
    { value: 'heater', label: 'Heater' },
    { value: 'other', label: 'Other' },
];

const rooms = ['Living Room', 'Bedroom', 'Kitchen', 'Bathroom', 'Utility', 'Office', 'Other'];

export default function DevicesPage() {
    const dispatch = useAppDispatch();
    const { devices, isLoading } = useAppSelector((state) => state.devices);
    const [addDialogOpen, setAddDialogOpen] = useState(false);
    const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
    const [selectedDevice, setSelectedDevice] = useState<Device | null>(null);
    const [newDevice, setNewDevice] = useState({
        name: '',
        type: 'light' as Device['type'],
        room: 'Living Room',
        power: 60,
    });

    useEffect(() => {
        dispatch(fetchDevices());
    }, [dispatch]);

    const handleToggle = (deviceId: string) => {
        dispatch(toggleDevice(deviceId));
    };

    const handleToggleAutomation = (deviceId: string) => {
        dispatch(toggleAutomation(deviceId));
    };

    const handleAddDevice = () => {
        dispatch(addDevice({
            ...newDevice,
            isOn: false,
            isOnline: true,
            dailyUsage: 0,
            automationEnabled: false,
        }));
        setAddDialogOpen(false);
        setNewDevice({ name: '', type: 'light', room: 'Living Room', power: 60 });
    };

    const handleDeleteDevice = () => {
        if (selectedDevice) {
            dispatch(removeDevice(selectedDevice.id));
            setDeleteDialogOpen(false);
            setSelectedDevice(null);
        }
    };

    const DeviceCard = ({ device }: { device: Device }) => (
        <motion.div
            layout
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            transition={{ duration: 0.2 }}
        >
            <PixelCard
                variant={device.isOn ? 'glow' : 'default'}
                glowColor={device.isOn ? pixelColors.status.online : undefined}
                hoverable
                sx={{
                    opacity: device.isOnline ? 1 : 0.5,
                    transition: 'all 0.3s ease',
                }}
            >
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                    <Box
                        sx={{
                            width: 48,
                            height: 48,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            backgroundColor: device.isOn
                                ? `${pixelColors.status.online}20`
                                : pixelColors.surface.main,
                            border: `2px solid ${device.isOn ? pixelColors.status.online : pixelColors.surface.light}`,
                            color: device.isOn ? pixelColors.status.online : pixelColors.text.secondary,
                            transition: 'all 0.3s ease',
                        }}
                    >
                        {deviceTypeIcons[device.type]}
                    </Box>
                    <Box sx={{ display: 'flex', gap: 0.5 }}>
                        <Chip
                            label={device.isOnline ? 'ONLINE' : 'OFFLINE'}
                            size="small"
                            sx={{
                                height: 20,
                                borderRadius: 0,
                                backgroundColor: device.isOnline
                                    ? `${pixelColors.status.online}20`
                                    : `${pixelColors.status.offline}20`,
                                color: device.isOnline
                                    ? pixelColors.status.online
                                    : pixelColors.status.offline,
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.4rem',
                                '& .MuiChip-label': {
                                    px: 1,
                                },
                            }}
                        />
                        <IconButton
                            size="small"
                            onClick={() => {
                                setSelectedDevice(device);
                                setDeleteDialogOpen(true);
                            }}
                            sx={{
                                color: pixelColors.text.disabled,
                                '&:hover': { color: pixelColors.status.offline },
                            }}
                        >
                            <Delete fontSize="small" />
                        </IconButton>
                    </Box>
                </Box>

                <Typography
                    sx={{
                        fontFamily: '"Inter", sans-serif',
                        fontSize: '1rem',
                        fontWeight: 600,
                        color: pixelColors.text.primary,
                        mb: 0.5,
                    }}
                >
                    {device.name}
                </Typography>

                <Typography
                    sx={{
                        fontFamily: '"Inter", sans-serif',
                        fontSize: '0.75rem',
                        color: pixelColors.text.secondary,
                        mb: 2,
                    }}
                >
                    {device.room}
                </Typography>

                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                    <Box>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.5rem',
                                color: pixelColors.text.disabled,
                                mb: 0.5,
                            }}
                        >
                            POWER
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.875rem',
                                color: pixelColors.text.primary,
                            }}
                        >
                            {device.power}W
                        </Typography>
                    </Box>
                    <Box>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.5rem',
                                color: pixelColors.text.disabled,
                                mb: 0.5,
                            }}
                        >
                            TODAY
                        </Typography>
                        <Typography
                            sx={{
                                fontFamily: '"Inter", sans-serif',
                                fontSize: '0.875rem',
                                color: pixelColors.text.primary,
                            }}
                        >
                            {device.dailyUsage.toFixed(2)} kWh
                        </Typography>
                    </Box>
                </Box>

                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', pt: 2, borderTop: `1px solid ${pixelColors.surface.light}` }}>
                    <PixelSwitch
                        checked={device.isOn}
                        onChange={() => handleToggle(device.id)}
                        disabled={!device.isOnline}
                        size="medium"
                    />
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Typography
                            sx={{
                                fontFamily: '"Press Start 2P", sans-serif',
                                fontSize: '0.4rem',
                                color: device.automationEnabled ? pixelColors.secondary.main : pixelColors.text.disabled,
                            }}
                        >
                            AI
                        </Typography>
                        <PixelSwitch
                            checked={device.automationEnabled}
                            onChange={() => handleToggleAutomation(device.id)}
                            disabled={!device.isOnline}
                            size="small"
                            showStatus={false}
                        />
                    </Box>
                </Box>
            </PixelCard>
        </motion.div>
    );

    return (
        <DashboardLayout>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                <Box>
                    <Typography
                        sx={{
                            fontFamily: '"Press Start 2P", sans-serif',
                            fontSize: '1.25rem',
                            color: pixelColors.text.primary,
                            mb: 1,
                        }}
                    >
                        DEVICES
                    </Typography>
                    <Typography
                        sx={{
                            fontFamily: '"Inter", sans-serif',
                            fontSize: '0.875rem',
                            color: pixelColors.text.secondary,
                        }}
                    >
                        Manage your smart home devices
                    </Typography>
                </Box>
                <PixelButton variant="primary" onClick={() => setAddDialogOpen(true)} pixelIcon={<Add />}>
                    ADD DEVICE
                </PixelButton>
            </Box>

            {/* Device Grid */}
            <Grid container spacing={3}>
                <AnimatePresence>
                    {isLoading
                        ? Array.from({ length: 6 }).map((_, i) => (
                            <Grid item xs={12} sm={6} md={4} lg={3} key={i}>
                                <Skeleton variant="rectangular" height={280} sx={{ borderRadius: 0 }} />
                            </Grid>
                        ))
                        : devices.map((device) => (
                            <Grid item xs={12} sm={6} md={4} lg={3} key={device.id}>
                                <DeviceCard device={device} />
                            </Grid>
                        ))}
                </AnimatePresence>
            </Grid>

            {/* Add Device Dialog */}
            <Dialog
                open={addDialogOpen}
                onClose={() => setAddDialogOpen(false)}
                PaperProps={{
                    sx: {
                        backgroundColor: pixelColors.background.paper,
                        border: `2px solid ${pixelColors.surface.light}`,
                        borderRadius: 0,
                        minWidth: 400,
                    },
                }}
            >
                <DialogTitle
                    sx={{
                        fontFamily: '"Press Start 2P", sans-serif',
                        fontSize: '0.875rem',
                        color: pixelColors.primary.main,
                        borderBottom: `2px solid ${pixelColors.surface.light}`,
                    }}
                >
                    ADD NEW DEVICE
                </DialogTitle>
                <DialogContent sx={{ pt: 3 }}>
                    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2.5, mt: 1 }}>
                        <PixelInput
                            pixelLabel="DEVICE NAME"
                            placeholder="Enter device name"
                            value={newDevice.name}
                            onChange={(e) => setNewDevice({ ...newDevice, name: e.target.value })}
                        />
                        <TextField
                            select
                            label="Device Type"
                            value={newDevice.type}
                            onChange={(e) => setNewDevice({ ...newDevice, type: e.target.value as Device['type'] })}
                            fullWidth
                            sx={{
                                '& .MuiOutlinedInput-root': {
                                    borderRadius: 0,
                                    '& fieldset': { borderWidth: 2 },
                                },
                            }}
                        >
                            {deviceTypes.map((type) => (
                                <MenuItem key={type.value} value={type.value}>
                                    {type.label}
                                </MenuItem>
                            ))}
                        </TextField>
                        <TextField
                            select
                            label="Room"
                            value={newDevice.room}
                            onChange={(e) => setNewDevice({ ...newDevice, room: e.target.value })}
                            fullWidth
                            sx={{
                                '& .MuiOutlinedInput-root': {
                                    borderRadius: 0,
                                    '& fieldset': { borderWidth: 2 },
                                },
                            }}
                        >
                            {rooms.map((room) => (
                                <MenuItem key={room} value={room}>
                                    {room}
                                </MenuItem>
                            ))}
                        </TextField>
                        <PixelInput
                            pixelLabel="POWER (WATTS)"
                            type="number"
                            placeholder="Enter power consumption"
                            value={newDevice.power.toString()}
                            onChange={(e) => setNewDevice({ ...newDevice, power: parseInt(e.target.value) || 0 })}
                        />
                    </Box>
                </DialogContent>
                <DialogActions sx={{ p: 2, borderTop: `2px solid ${pixelColors.surface.light}` }}>
                    <PixelButton variant="ghost" onClick={() => setAddDialogOpen(false)}>
                        CANCEL
                    </PixelButton>
                    <PixelButton variant="primary" onClick={handleAddDevice} disabled={!newDevice.name}>
                        ADD
                    </PixelButton>
                </DialogActions>
            </Dialog>

            {/* Delete Confirmation Dialog */}
            <Dialog
                open={deleteDialogOpen}
                onClose={() => setDeleteDialogOpen(false)}
                PaperProps={{
                    sx: {
                        backgroundColor: pixelColors.background.paper,
                        border: `2px solid ${pixelColors.status.offline}`,
                        borderRadius: 0,
                    },
                }}
            >
                <DialogTitle
                    sx={{
                        fontFamily: '"Press Start 2P", sans-serif',
                        fontSize: '0.75rem',
                        color: pixelColors.status.offline,
                    }}
                >
                    DELETE DEVICE?
                </DialogTitle>
                <DialogContent>
                    <Typography sx={{ color: pixelColors.text.secondary }}>
                        Are you sure you want to remove "{selectedDevice?.name}" from your devices?
                    </Typography>
                </DialogContent>
                <DialogActions sx={{ p: 2 }}>
                    <PixelButton variant="ghost" onClick={() => setDeleteDialogOpen(false)}>
                        CANCEL
                    </PixelButton>
                    <PixelButton variant="danger" onClick={handleDeleteDevice}>
                        DELETE
                    </PixelButton>
                </DialogActions>
            </Dialog>
        </DashboardLayout>
    );
}
