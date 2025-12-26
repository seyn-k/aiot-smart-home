import { createTheme } from '@mui/material/styles';

// Professional Pixel Theme Color Palette (No Neon)
export const pixelColors = {
    // Primary - Deep Teal (professional, tech-forward)
    primary: {
        main: '#2A9D8F',
        light: '#48B5A9',
        dark: '#1E7A6E',
        contrastText: '#FFFFFF',
    },
    // Secondary - Warm Coral (energy, warmth)
    secondary: {
        main: '#E76F51',
        light: '#EC8B73',
        dark: '#C55A3F',
        contrastText: '#FFFFFF',
    },
    // Background colors
    background: {
        default: '#1A1D24',
        paper: '#22262F',
    },
    // Surface colors for cards, panels
    surface: {
        main: '#2A2F3A',
        light: '#3D4452',
        dark: '#1A1D24',
    },
    // Text colors
    text: {
        primary: '#F4F5F7',
        secondary: '#A0A8B8',
        disabled: '#6B7280',
    },
    // Status indicators
    status: {
        online: '#4ADE80',    // Green - success
        offline: '#F87171',   // Red - error
        warning: '#FBBF24',   // Amber - warning
        info: '#60A5FA',      // Blue - info
    },
    // Accent colors
    accent: {
        blue: '#3B82F6',
        purple: '#8B5CF6',
        yellow: '#F59E0B',
        green: '#10B981',
    },
};

// Dark theme
export const darkTheme = createTheme({
    palette: {
        mode: 'dark',
        primary: {
            main: pixelColors.primary.main,
            light: pixelColors.primary.light,
            dark: pixelColors.primary.dark,
        },
        secondary: {
            main: pixelColors.secondary.main,
            light: pixelColors.secondary.light,
            dark: pixelColors.secondary.dark,
        },
        background: {
            default: pixelColors.background.default,
            paper: pixelColors.background.paper,
        },
        text: {
            primary: pixelColors.text.primary,
            secondary: pixelColors.text.secondary,
            disabled: pixelColors.text.disabled,
        },
        success: { main: pixelColors.status.online },
        error: { main: pixelColors.status.offline },
        warning: { main: pixelColors.status.warning },
        info: { main: pixelColors.status.info },
    },
    typography: {
        fontFamily: '"Inter", "Roboto", "Helvetica", sans-serif',
        h1: {
            fontFamily: '"Press Start 2P", monospace',
            fontSize: '1.75rem',
            fontWeight: 400,
        },
        h2: {
            fontFamily: '"Press Start 2P", monospace',
            fontSize: '1.25rem',
            fontWeight: 400,
        },
        h3: {
            fontFamily: '"Press Start 2P", monospace',
            fontSize: '1rem',
            fontWeight: 400,
        },
        h4: {
            fontFamily: '"Press Start 2P", monospace',
            fontSize: '0.875rem',
            fontWeight: 400,
        },
        h5: {
            fontFamily: '"Press Start 2P", monospace',
            fontSize: '0.75rem',
            fontWeight: 400,
        },
        h6: {
            fontFamily: '"Press Start 2P", monospace',
            fontSize: '0.625rem',
            fontWeight: 400,
        },
        body1: {
            fontFamily: '"Inter", sans-serif',
            fontSize: '0.9375rem',
        },
        body2: {
            fontFamily: '"Inter", sans-serif',
            fontSize: '0.8125rem',
        },
        button: {
            fontFamily: '"Press Start 2P", monospace',
            fontSize: '0.625rem',
            textTransform: 'uppercase',
        },
    },
    shape: {
        borderRadius: 0, // Pixel-style sharp corners
    },
    components: {
        MuiCssBaseline: {
            styleOverrides: {
                body: {
                    scrollbarWidth: 'thin',
                    scrollbarColor: `${pixelColors.primary.main} ${pixelColors.background.default}`,
                },
            },
        },
        MuiButton: {
            styleOverrides: {
                root: {
                    borderRadius: 0,
                    boxShadow: `3px 3px 0px ${pixelColors.primary.dark}`,
                    border: `2px solid ${pixelColors.primary.main}`,
                    transition: 'all 0.15s ease',
                    '&:hover': {
                        transform: 'translate(-1px, -1px)',
                        boxShadow: `4px 4px 0px ${pixelColors.primary.dark}`,
                    },
                    '&:active': {
                        transform: 'translate(2px, 2px)',
                        boxShadow: `1px 1px 0px ${pixelColors.primary.dark}`,
                    },
                },
            },
        },
        MuiCard: {
            styleOverrides: {
                root: {
                    borderRadius: 0,
                    border: `2px solid ${pixelColors.surface.light}`,
                    backgroundColor: pixelColors.background.paper,
                    boxShadow: `4px 4px 0px ${pixelColors.surface.dark}`,
                },
            },
        },
        MuiPaper: {
            styleOverrides: {
                root: {
                    borderRadius: 0,
                    backgroundImage: 'none',
                },
            },
        },
        MuiTextField: {
            styleOverrides: {
                root: {
                    '& .MuiOutlinedInput-root': {
                        borderRadius: 0,
                        '& fieldset': {
                            borderWidth: 2,
                            borderColor: pixelColors.surface.light,
                        },
                        '&:hover fieldset': {
                            borderColor: pixelColors.primary.light,
                        },
                        '&.Mui-focused fieldset': {
                            borderColor: pixelColors.primary.main,
                        },
                    },
                },
            },
        },
        MuiSwitch: {
            styleOverrides: {
                root: {
                    width: 70,
                    height: 32,
                    padding: 0,
                    marginLeft: 8,
                },
                switchBase: {
                    padding: 4,
                    transitionDuration: '200ms',
                    '&.Mui-checked': {
                        transform: 'translateX(38px)',
                        color: '#FFFFFF',
                        '& + .MuiSwitch-track': {
                            backgroundColor: pixelColors.status.online,
                            opacity: 1,
                            border: 0,
                            '&:before': {
                                opacity: 1,
                            },
                            '&:after': {
                                opacity: 0,
                            },
                        },
                    },
                },
                thumb: {
                    width: 24,
                    height: 24,
                    borderRadius: 4,
                    boxShadow: 'none',
                    backgroundColor: '#FFFFFF',
                },
                track: {
                    borderRadius: 4,
                    opacity: 1,
                    backgroundColor: pixelColors.status.offline,
                    border: 'none',
                    position: 'relative',
                    transition: 'background-color 0.2s',
                    '&:before': {
                        content: '"ON"',
                        position: 'absolute',
                        left: 6,
                        top: '50%',
                        transform: 'translateY(-50%)',
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: '8px',
                        color: '#FFFFFF',
                        fontWeight: 'bold',
                        opacity: 0,
                        transition: 'opacity 0.2s',
                    },
                    '&:after': {
                        content: '"OFF"',
                        position: 'absolute',
                        right: 6,
                        top: '50%',
                        transform: 'translateY(-50%)',
                        fontFamily: '"Press Start 2P", monospace',
                        fontSize: '8px',
                        color: '#FFFFFF',
                        fontWeight: 'bold',
                        opacity: 1,
                        transition: 'opacity 0.2s',
                    },
                },
            },
        },
        MuiChip: {
            styleOverrides: {
                root: {
                    borderRadius: 0,
                    fontFamily: '"Press Start 2P", monospace',
                    fontSize: '0.5rem',
                },
            },
        },
        MuiTooltip: {
            styleOverrides: {
                tooltip: {
                    borderRadius: 0,
                    backgroundColor: pixelColors.surface.main,
                    border: `2px solid ${pixelColors.primary.main}`,
                    fontFamily: '"Inter", sans-serif',
                },
            },
        },
        MuiDrawer: {
            styleOverrides: {
                paper: {
                    borderRadius: 0,
                    backgroundColor: pixelColors.background.paper,
                },
            },
        },
        MuiAppBar: {
            styleOverrides: {
                root: {
                    backgroundColor: pixelColors.background.paper,
                    borderBottom: `2px solid ${pixelColors.surface.light}`,
                    boxShadow: 'none',
                },
            },
        },
    },
});

// Light theme
export const lightTheme = createTheme({
    ...darkTheme,
    palette: {
        mode: 'light',
        primary: {
            main: pixelColors.primary.main,
            light: pixelColors.primary.light,
            dark: pixelColors.primary.dark,
        },
        secondary: {
            main: pixelColors.secondary.main,
            light: pixelColors.secondary.light,
            dark: pixelColors.secondary.dark,
        },
        background: {
            default: '#F8FAFC',
            paper: '#FFFFFF',
        },
        text: {
            primary: '#1E293B',
            secondary: '#64748B',
            disabled: '#94A3B8',
        },
    },
});
