import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';

interface UsagePattern {
    id: string;
    deviceId: string;
    deviceName: string;
    pattern: string;
    schedule: string;
    confidence: number;
}

interface AutomationRule {
    id: string;
    name: string;
    description: string;
    isActive: boolean;
    triggeredCount: number;
    lastTriggered: string | null;
    deviceIds: string[];
    conditions: string;
    action: string;
}

interface AISuggestion {
    id: string;
    title: string;
    description: string;
    potentialSavings: number;
    priority: 'high' | 'medium' | 'low';
    deviceIds: string[];
}

interface AutomationState {
    isAutoModeEnabled: boolean;
    usagePatterns: UsagePattern[];
    automationRules: AutomationRule[];
    aiSuggestions: AISuggestion[];
    isLoading: boolean;
    error: string | null;
}

const initialState: AutomationState = {
    isAutoModeEnabled: true,
    usagePatterns: [],
    automationRules: [],
    aiSuggestions: [],
    isLoading: false,
    error: null,
};

// Mock data
const mockPatterns: UsagePattern[] = [
    {
        id: '1',
        deviceId: '1',
        deviceName: 'Living Room Light',
        pattern: 'Usually ON from 6 PM to 11 PM',
        schedule: 'Weekdays',
        confidence: 92,
    },
    {
        id: '2',
        deviceId: '2',
        deviceName: 'Bedroom AC',
        pattern: 'Runs at 24°C from 10 PM to 6 AM',
        schedule: 'Daily',
        confidence: 88,
    },
    {
        id: '3',
        deviceId: '4',
        deviceName: 'Smart TV',
        pattern: 'Active 7 PM to 10 PM on weekends',
        schedule: 'Weekends',
        confidence: 75,
    },
];

const mockRules: AutomationRule[] = [
    {
        id: '1',
        name: 'Night Mode',
        description: 'Dim lights and reduce AC power after 11 PM',
        isActive: true,
        triggeredCount: 45,
        lastTriggered: new Date(Date.now() - 1000 * 60 * 60 * 8).toISOString(),
        deviceIds: ['1', '2'],
        conditions: 'Time >= 11:00 PM',
        action: 'Reduce power by 30%',
    },
    {
        id: '2',
        name: 'Away Mode',
        description: 'Turn off non-essential devices when no motion detected',
        isActive: true,
        triggeredCount: 12,
        lastTriggered: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString(),
        deviceIds: ['1', '3', '4'],
        conditions: 'No motion for 30 mins',
        action: 'Turn OFF devices',
    },
    {
        id: '3',
        name: 'Peak Hour Saver',
        description: 'Reduce high-power device usage during peak hours',
        isActive: false,
        triggeredCount: 8,
        lastTriggered: new Date(Date.now() - 1000 * 60 * 60 * 48).toISOString(),
        deviceIds: ['2', '6'],
        conditions: 'Time between 2 PM - 6 PM',
        action: 'Delay or reduce power',
    },
];

const mockSuggestions: AISuggestion[] = [
    {
        id: '1',
        title: 'Optimize AC Schedule',
        description: 'Your AC runs 2 hours longer than needed. Adjusting the schedule could save energy.',
        potentialSavings: 15,
        priority: 'high',
        deviceIds: ['2'],
    },
    {
        id: '2',
        title: 'Smart Lighting Pattern',
        description: 'Living room light is often left on during daylight. Consider motion-based control.',
        potentialSavings: 8,
        priority: 'medium',
        deviceIds: ['1'],
    },
    {
        id: '3',
        title: 'Standby Power Reduction',
        description: 'TV and washer consume standby power. Enable smart shutoff.',
        potentialSavings: 5,
        priority: 'low',
        deviceIds: ['4', '6'],
    },
];

// Async thunks
export const fetchAutomationData = createAsyncThunk(
    'automation/fetchAll',
    async (_, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 700));
            return {
                patterns: mockPatterns,
                rules: mockRules,
                suggestions: mockSuggestions,
            };
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

export const toggleAutoMode = createAsyncThunk(
    'automation/toggleAutoMode',
    async (_, { getState, rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 300));
            return true;
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

export const toggleRule = createAsyncThunk(
    'automation/toggleRule',
    async (ruleId: string, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 300));
            return ruleId;
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

export const applySuggestion = createAsyncThunk(
    'automation/applySuggestion',
    async (suggestionId: string, { rejectWithValue }) => {
        try {
            await new Promise((resolve) => setTimeout(resolve, 500));
            return suggestionId;
        } catch (error: any) {
            return rejectWithValue(error.message);
        }
    }
);

const automationSlice = createSlice({
    name: 'automation',
    initialState,
    reducers: {
        setAutoMode: (state, action: PayloadAction<boolean>) => {
            state.isAutoModeEnabled = action.payload;
        },
        clearError: (state) => {
            state.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(fetchAutomationData.pending, (state) => {
                state.isLoading = true;
                state.error = null;
            })
            .addCase(fetchAutomationData.fulfilled, (state, action) => {
                state.isLoading = false;
                state.usagePatterns = action.payload.patterns;
                state.automationRules = action.payload.rules;
                state.aiSuggestions = action.payload.suggestions;
            })
            .addCase(fetchAutomationData.rejected, (state, action) => {
                state.isLoading = false;
                state.error = action.payload as string;
            })
            .addCase(toggleAutoMode.fulfilled, (state) => {
                state.isAutoModeEnabled = !state.isAutoModeEnabled;
            })
            .addCase(toggleRule.fulfilled, (state, action) => {
                const rule = state.automationRules.find((r) => r.id === action.payload);
                if (rule) {
                    rule.isActive = !rule.isActive;
                }
            })
            .addCase(applySuggestion.fulfilled, (state, action) => {
                state.aiSuggestions = state.aiSuggestions.filter(
                    (s) => s.id !== action.payload
                );
            });
    },
});

export const { setAutoMode, clearError } = automationSlice.actions;
export default automationSlice.reducer;
