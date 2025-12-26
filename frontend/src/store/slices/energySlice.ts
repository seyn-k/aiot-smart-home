import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';

interface EnergyDataPoint {
    time: string;
    usage: number;
}

export interface DailyUsage {
    date: string;
    usage: number;
    cost: number;
}

interface EnergyState {
    currentUsage: number; // kW
    dailyUsage: number; // kWh
    monthlyUsage: number; // kWh
    monthlyCost: number;
    savings: number; // percentage saved this month
    realTimeData: EnergyDataPoint[];
    dailyHistory: DailyUsage[];
    weeklyHistory: DailyUsage[];
    monthlyHistory: DailyUsage[];
    isLoading: boolean;
    error: string | null;
}

const initialState: EnergyState = {
    currentUsage: 2.4,
    dailyUsage: 18.5,
    monthlyUsage: 420,
    monthlyCost: 63.0,
    savings: 15,
    realTimeData: [],
    dailyHistory: [],
    weeklyHistory: [],
    monthlyHistory: [],
    isLoading: false,
    error: null,
};

// Generate mock data
const generateRealTimeData = (): EnergyDataPoint[] => {
    const data: EnergyDataPoint[] = [];
    const now = new Date();
    for (let i = 23; i >= 0; i--) {
        const time = new Date(now.getTime() - i * 60 * 60 * 1000);
        data.push({
            time: time.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            usage: Math.random() * 3 + 1,
        });
    }
    return data;
};

const generateDailyHistory = (): DailyUsage[] => {
    const data: DailyUsage[] = [];
    const now = new Date();
    for (let i = 6; i >= 0; i--) {
        const date = new Date(now.getTime() - i * 24 * 60 * 60 * 1000);
        const usage = Math.random() * 10 + 15;
        data.push({
            date: date.toLocaleDateString([], { weekday: 'short' }),
            usage: Number(usage.toFixed(1)),
            cost: Number((usage * 0.15).toFixed(2)),
        });
    }
    return data;
};

const generateWeeklyHistory = (): DailyUsage[] => {
    const data: DailyUsage[] = [];
    for (let i = 3; i >= 0; i--) {
        const usage = Math.random() * 50 + 100;
        data.push({
            date: `Week ${4 - i}`,
            usage: Number(usage.toFixed(1)),
            cost: Number((usage * 0.15).toFixed(2)),
        });
    }
    return data;
};

const generateMonthlyHistory = (): DailyUsage[] => {
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
    return months.map((month) => {
        const usage = Math.random() * 100 + 350;
        return {
            date: month,
            usage: Number(usage.toFixed(1)),
            cost: Number((usage * 0.15).toFixed(2)),
        };
    });
};

// Async thunks
export const fetchEnergyData = createAsyncThunk(
    'energy/fetchAll',
    async (_, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 600));
            return {
                currentUsage: 2.4 + Math.random() * 0.5,
                dailyUsage: 18.5 + Math.random() * 2,
                monthlyUsage: 420 + Math.random() * 30,
                monthlyCost: 63.0 + Math.random() * 5,
                savings: 15 + Math.random() * 5,
                realTimeData: generateRealTimeData(),
                dailyHistory: generateDailyHistory(),
                weeklyHistory: generateWeeklyHistory(),
                monthlyHistory: generateMonthlyHistory(),
            };
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

export const fetchRealTimeUsage = createAsyncThunk(
    'energy/fetchRealTime',
    async (_, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 200));
            return {
                currentUsage: 2 + Math.random() * 1.5,
                newDataPoint: {
                    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                    usage: 2 + Math.random() * 1.5,
                },
            };
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

const energySlice = createSlice({
    name: 'energy',
    initialState,
    reducers: {
        updateCurrentUsage: (state, action: PayloadAction<number>) => {
            state.currentUsage = action.payload;
        },
        addRealTimeDataPoint: (state, action: PayloadAction<EnergyDataPoint>) => {
            state.realTimeData.push(action.payload);
            if (state.realTimeData.length > 24) {
                state.realTimeData.shift();
            }
        },
        clearError: (state) => {
            state.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchEnergyData.pending, (state) => {
                state.isLoading = true;
                state.error = null;
            })
            .addCase(fetchEnergyData.fulfilled, (state, action) => {
                state.isLoading = false;
                state.currentUsage = action.payload.currentUsage;
                state.dailyUsage = action.payload.dailyUsage;
                state.monthlyUsage = action.payload.monthlyUsage;
                state.monthlyCost = action.payload.monthlyCost;
                state.savings = action.payload.savings;
                state.realTimeData = action.payload.realTimeData;
                state.dailyHistory = action.payload.dailyHistory;
                state.weeklyHistory = action.payload.weeklyHistory;
                state.monthlyHistory = action.payload.monthlyHistory;
            })
            .addCase(fetchEnergyData.rejected, (state, action) => {
                state.isLoading = false;
                state.error = action.payload as string;
            })
            .addCase(fetchRealTimeUsage.fulfilled, (state, action) => {
                state.currentUsage = action.payload.currentUsage;
                state.realTimeData.push(action.payload.newDataPoint);
                if (state.realTimeData.length > 24) {
                    state.realTimeData.shift();
                }
            });
    },
});

export const { updateCurrentUsage, addRealTimeDataPoint, clearError } = energySlice.actions;
export default energySlice.reducer;
