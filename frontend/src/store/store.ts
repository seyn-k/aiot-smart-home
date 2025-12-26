import { configureStore } from '@reduxjs/toolkit';
import authReducer from './slices/authSlice';
import devicesReducer from './slices/devicesSlice';
import energyReducer from './slices/energySlice';
import automationReducer from './slices/automationSlice';

export const store = configureStore({
    reducer: {
        auth: authReducer,
        devices: devicesReducer,
        energy: energyReducer,
        automation: automationReducer,
    },
    middleware: (getDefaultMiddleware) =>
        getDefaultMiddleware({
            serializableCheck: false,
        }),
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
