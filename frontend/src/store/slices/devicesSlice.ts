import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';

export interface Device {
    id: string;
    name: string;
    type: 'light' | 'ac' | 'fan' | 'tv' | 'refrigerator' | 'washer' | 'heater' | 'other';
    room: string;
    isOn: boolean;
    isOnline: boolean;
    power: number; // watts
    dailyUsage: number; // kWh
    automationEnabled: boolean;
    lastUpdated: string;
}

interface DevicesState {
    devices: Device[];
    isLoading: boolean;
    error: string | null;
    selectedDevice: Device | null;
}

const initialState: DevicesState = {
    devices: [],
    isLoading: false,
    error: null,
    selectedDevice: null,
};

// Mock devices for demo
const mockDevices: Device[] = [
    {
        id: '1',
        name: 'Living Room Light',
        type: 'light',
        room: 'Living Room',
        isOn: true,
        isOnline: true,
        power: 60,
        dailyUsage: 0.48,
        automationEnabled: true,
        lastUpdated: new Date().toISOString(),
    },
    {
        id: '2',
        name: 'Bedroom AC',
        type: 'ac',
        room: 'Bedroom',
        isOn: false,
        isOnline: true,
        power: 1500,
        dailyUsage: 6.5,
        automationEnabled: true,
        lastUpdated: new Date().toISOString(),
    },
    {
        id: '3',
        name: 'Kitchen Fan',
        type: 'fan',
        room: 'Kitchen',
        isOn: true,
        isOnline: true,
        power: 75,
        dailyUsage: 0.6,
        automationEnabled: false,
        lastUpdated: new Date().toISOString(),
    },
    {
        id: '4',
        name: 'Smart TV',
        type: 'tv',
        room: 'Living Room',
        isOn: false,
        isOnline: true,
        power: 120,
        dailyUsage: 0.96,
        automationEnabled: true,
        lastUpdated: new Date().toISOString(),
    },
    {
        id: '5',
        name: 'Refrigerator',
        type: 'refrigerator',
        room: 'Kitchen',
        isOn: true,
        isOnline: true,
        power: 150,
        dailyUsage: 3.6,
        automationEnabled: false,
        lastUpdated: new Date().toISOString(),
    },
    {
        id: '6',
        name: 'Washing Machine',
        type: 'washer',
        room: 'Utility',
        isOn: false,
        isOnline: true,
        power: 500,
        dailyUsage: 1.0,
        automationEnabled: true,
        lastUpdated: new Date().toISOString(),
    },
];

// Async thunks
export const fetchDevices = createAsyncThunk('devices/fetchAll', async (_, { rejectWithValue }) => {
    try {
        // Mock API call
        await new Promise((resolve) => setTimeout(resolve, 800));
        return mockDevices;
    } catch (error: any) {
        return rejectWithValue(error.message);
    }
});

export const toggleDevice = createAsyncThunk(
    'devices/toggle',
    async (deviceId: string, { getState, rejectWithValue }) => {
        try {
            // Mock API call
            await new Promise((resolve) => setTimeout(resolve, 300));
            return deviceId;
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

export const addDevice = createAsyncThunk(
    'devices/add',
    async (device: Omit<Device, 'id' | 'lastUpdated'>, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 500));
            const newDevice: Device = {
                ...device,
                id: Date.now().toString(),
                lastUpdated: new Date().toISOString(),
            };
            return newDevice;
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

export const removeDevice = createAsyncThunk(
    'devices/remove',
    async (deviceId: string, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 300));
            return deviceId;
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

export const toggleAutomation = createAsyncThunk(
    'devices/toggleAutomation',
    async (deviceId: string, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 300));
            return deviceId;
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

const devicesSlice = createSlice({
    name: 'devices',
    initialState,
    reducers: {
        selectDevice: (state, action: PayloadAction<string | null>) => {
            state.selectedDevice =
                state.devices.find((d) => d.id === action.payload) || null;
        },
        updateDeviceStatus: (
            state,
            action: PayloadAction<{ id: string; isOn: boolean; power?: number }>
        ) => {
            const device = state.devices.find((d) => d.id === action.payload.id);
            if (device) {
                device.isOn = action.payload.isOn;
                if (action.payload.power !== undefined) {
                    device.power = action.payload.power;
                }
                device.lastUpdated = new Date().toISOString();
            }
        },
        clearError: (state) => {
            state.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            // Fetch devices
            .addCase(fetchDevices.pending, (state) => {
                state.isLoading = true;
                state.error = null;
            })
            .addCase(fetchDevices.fulfilled, (state, action) => {
                state.isLoading = false;
                state.devices = action.payload;
            })
            .addCase(fetchDevices.rejected, (state, action) => {
                state.isLoading = false;
                state.error = action.payload as string;
            })
            // Toggle device
            .addCase(toggleDevice.fulfilled, (state, action) => {
                const device = state.devices.find((d) => d.id === action.payload);
                if (device) {
                    device.isOn = !device.isOn;
                    device.lastUpdated = new Date().toISOString();
                }
            })
            // Add device
            .addCase(addDevice.fulfilled, (state, action) => {
                state.devices.push(action.payload);
            })
            // Remove device
            .addCase(removeDevice.fulfilled, (state, action) => {
                state.devices = state.devices.filter((d) => d.id !== action.payload);
            })
            // Toggle automation
            .addCase(toggleAutomation.fulfilled, (state, action) => {
                const device = state.devices.find((d) => d.id === action.payload);
                if (device) {
                    device.automationEnabled = !device.automationEnabled;
                    device.lastUpdated = new Date().toISOString();
                }
            });
    },
});

export const { selectDevice, updateDeviceStatus, clearError } = devicesSlice.actions;
export default devicesSlice.reducer;
