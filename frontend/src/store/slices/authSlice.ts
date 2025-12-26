import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';

interface User {
    id: string;
    email: string;
    name: string;
    avatar?: string;
}

interface AuthState {
    user: User | null;
    token: string | null;
    isAuthenticated: boolean;
    isLoading: boolean;
    error: string | null;
}

const initialState: AuthState = {
    user: null,
    token: null,
    isAuthenticated: false,
    isLoading: false,
    error: null,
};

// Async thunks for authentication
export const login = createAsyncThunk(
    'auth/login',
    async (credentials: { email: string; password: string }, { rejectWithValue }) => {
        try {
            // Mock login - replace with actual API call
            await new Promise((resolve) => setTimeout(resolve, 1000));

            // Simulate successful login
            const mockUser = {
                id: '1',
                email: credentials.email,
                name: 'Smart Home User',
            };
            const mockToken = 'mock-jwt-token-' + Date.now();

            // Store token
            localStorage.setItem('token', mockToken);

            return { user: mockUser, token: mockToken };
        } catch (error: any) {
            return rejectWithValue(error.message || 'Login failed');
        }
    }
);

export const signup = createAsyncThunk(
    'auth/signup',
    async (data: { email: string; password: string; name: string }, { rejectWithValue }) => {
        try {
            // Mock signup - replace with actual API call
            await new Promise((resolve) => setTimeout(resolve, 1000));

            const mockUser = {
                id: '1',
                email: data.email,
                name: data.name,
            };
            const mockToken = 'mock-jwt-token-' + Date.now();

            localStorage.setItem('token', mockToken);

            return { user: mockUser, token: mockToken };
        } catch (error: any) {
            return rejectWithValue(error.message || 'Signup failed');
        }
    }
);

export const checkAuth = createAsyncThunk('auth/check', async (_, { rejectWithValue }) => {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            throw new Error('No token found');
        }

        // Mock token validation - replace with actual API call
        await new Promise((resolve) => setTimeout(resolve, 500));

        const mockUser = {
            id: '1',
            email: 'user@example.com',
            name: 'Smart Home User',
        };

        return { user: mockUser, token };
    } catch (error: any) {
        localStorage.removeItem('token');
        return rejectWithValue(error.message);
    }
});

const authSlice = createSlice({
    name: 'auth',
    initialState,
    reducers: {
        logout: (state) => {
            state.user = null;
            state.token = null;
            state.isAuthenticated = false;
            localStorage.removeItem('token');
        },
        clearError: (state) => {
            state.error = null;
        },
        setUser: (state, action: PayloadAction<User>) => {
            state.user = action.payload;
        },
    },
    extraReducers: (builder) => {
        builder
            // Login
            .addCase(login.pending, (state) => {
                state.isLoading = true;
                state.error = null;
            })
            .addCase(login.fulfilled, (state, action) => {
                state.isLoading = false;
                state.isAuthenticated = true;
                state.user = action.payload.user;
                state.token = action.payload.token;
            })
            .addCase(login.rejected, (state, action) => {
                state.isLoading = false;
                state.error = action.payload as string;
            })
            // Signup
            .addCase(signup.pending, (state) => {
                state.isLoading = true;
                state.error = null;
            })
            .addCase(signup.fulfilled, (state, action) => {
                state.isLoading = false;
                state.isAuthenticated = true;
                state.user = action.payload.user;
                state.token = action.payload.token;
            })
            .addCase(signup.rejected, (state, action) => {
                state.isLoading = false;
                state.error = action.payload as string;
            })
            // Check Auth
            .addCase(checkAuth.pending, (state) => {
                state.isLoading = true;
            })
            .addCase(checkAuth.fulfilled, (state, action) => {
                state.isLoading = false;
                state.isAuthenticated = true;
                state.user = action.payload.user;
                state.token = action.payload.token;
            })
            .addCase(checkAuth.rejected, (state) => {
                state.isLoading = false;
                state.isAuthenticated = false;
                state.user = null;
                state.token = null;
            });
    },
});

export const { logout, clearError, setUser } = authSlice.actions;
export default authSlice.reducer;
