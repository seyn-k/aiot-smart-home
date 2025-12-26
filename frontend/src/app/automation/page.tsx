'use client';

import React, { useEffect } from 'react';
import { Box, Grid, Typography, Chip, LinearProgress, Skeleton } from '@mui/material';
import {
    AutoMode,
    Psychology,
    Schedule,
    TipsAndUpdates,
    CheckCircle,
    AccessTime,
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { DashboardLayout } from '@/components/layout';
import { PixelCard, PixelButton, PixelSwitch, PixelProgress } from '@/components/ui';
import { pixelColors } from '@/theme';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import {
    fetchAutomationData,
    toggleAutoMode,
    toggleRule,
    applySuggestion,
} from '@/store/slices/automationSlice';

export default function AutomationPage() {
    const dispatch = useAppDispatch();
    const {
        isAutoModeEnabled,
        usagePatterns,
        automationRules,
        aiSuggestions,
        isLoading,
    } = useAppSelector((state) => state.automation);

    useEffect(() => {
        dispatch(fetchAutomationData());
    }, [dispatch]);

    const handleToggleAutoMode = () => {
        dispatch(toggleAutoMode());
    };

    const handleToggleRule = (ruleId: string) => {
        dispatch(toggleRule(ruleId));
    };

    const handleApplySuggestion = (suggestionId: string) => {
        dispatch(applySuggestion(suggestionId));
    };

    const getPriorityColor = (priority: 'high' | 'medium' | 'low') => {
        switch (priority) {
            case 'high':
                return pixelColors.status.offline;
            case 'medium':
                return pixelColors.status.warning;
            case 'low':
                return pixelColors.status.info;
        }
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
                    AUTOMATION
                </Typography>
                <Typography
                    sx={{
                        fontFamily: '"Inter", sans-serif',
                        fontSize: '0.875rem',
                        color: pixelColors.text.secondary,
                    }}
                >
                    AI-powered energy optimization and device automation
                </Typography>
            </Box>

            <Grid container spacing={3}>
                {/* Auto Mode Master Switch */}
                <Grid item xs={12}>
                    <PixelCard variant={isAutoModeEnabled ? 'glow' : 'default'} glowColor={pixelColors.secondary.main}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                                <Box
                                    sx={{
                                        width: 56,
                                        height: 56,
                                        display: 'flex',
                                        alignItems: 'center',
                                        justifyContent: 'center',
                                        backgroundColor: isAutoModeEnabled
                                            ? `${pixelColors.secondary.main}20`
                                            : pixelColors.surface.main,
                                        border: `2px solid ${isAutoModeEnabled ? pixelColors.secondary.main : pixelColors.surface.light}`,
                                    }}
                                >
                                    <AutoMode
                                        sx={{
                                            fontSize: 32,
                                            color: isAutoModeEnabled ? pixelColors.secondary.main : pixelColors.text.disabled,
                                            animation: isAutoModeEnabled ? 'spin 3s linear infinite' : 'none',
                                            '@keyframes spin': {
                                                '0%': { transform: 'rotate(0deg)' },
                                                '100%': { transform: 'rotate(360deg)' },
                                            },
                                        }}
                                    />
                                </Box>
                                <Box>
                                    <Typography
                                        sx={{
                                            fontFamily: '"Press Start 2P", sans-serif',
                                            fontSize: '1rem',
                                            color: isAutoModeEnabled ? pixelColors.secondary.main : pixelColors.text.primary,
                                            mb: 0.5,
                                        }}
                                    >
                                        AI AUTO MODE
                                    </Typography>
                                    <Typography
                                        sx={{
                                            fontFamily: '"Inter", sans-serif',
                                            fontSize: '0.875rem',
                                            color: pixelColors.text.secondary,
                                        }}
                                    >
                                        {isAutoModeEnabled
                                            ? 'AI is actively managing your devices for optimal energy usage'
                                            : 'Enable to let AI automatically control your devices'}
                                    </Typography>
                                </Box>
                            </Box>
                            <PixelSwitch
                                checked={isAutoModeEnabled}
                                onChange={handleToggleAutoMode}
                                size="large"
                            />
                        </Box>
                    </PixelCard>
                </Grid>

                {/* Usage Patterns */}
                <Grid item xs={12} md={6}>
                    <PixelCard variant="default" title="LEARNED PATTERNS" subtitle="AI-detected usage behaviors">
                        {isLoading ? (
                            <Skeleton variant="rectangular" height={200} sx={{ borderRadius: 0 }} />
                        ) : (
                            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
                                {usagePatterns.map((pattern, index) => (
                                    <motion.div
                                        key={pattern.id}
                                        initial={{ opacity: 0, x: -10 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        transition={{ delay: index * 0.1 }}
                                    >
                                        <Box
                                            sx={{
                                                p: 2,
                                                backgroundColor: pixelColors.surface.dark,
                                                border: `1px solid ${pixelColors.surface.light}`,
                                            }}
                                        >
                                            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
                                                <Typography
                                                    sx={{
                                                        fontFamily: '"Inter", sans-serif',
                                                        fontSize: '0.875rem',
                                                        fontWeight: 600,
                                                        color: pixelColors.text.primary,
                                                    }}
                                                >
                                                    {pattern.deviceName}
                                                </Typography>
                                                <Chip
                                                    label={pattern.schedule}
                                                    size="small"
                                                    sx={{
                                                        height: 18,
                                                        borderRadius: 0,
                                                        backgroundColor: `${pixelColors.primary.main}20`,
                                                        color: pixelColors.primary.main,
                                                        fontSize: '0.625rem',
                                                    }}
                                                />
                                            </Box>
                                            <Typography
                                                sx={{
                                                    fontFamily: '"Inter", sans-serif',
                                                    fontSize: '0.75rem',
                                                    color: pixelColors.text.secondary,
                                                    mb: 1.5,
                                                }}
                                            >
                                                {pattern.pattern}
                                            </Typography>
                                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                <Psychology sx={{ fontSize: 14, color: pixelColors.secondary.main }} />
                                                <PixelProgress value={pattern.confidence} showValue size="small" color="secondary" />
                                            </Box>
                                        </Box>
                                    </motion.div>
                                ))}
                            </Box>
                        )}
                    </PixelCard>
                </Grid>

                {/* Automation Rules */}
                <Grid item xs={12} md={6}>
                    <PixelCard variant="default" title="AUTOMATION RULES" subtitle="Active energy-saving rules">
                        {isLoading ? (
                            <Skeleton variant="rectangular" height={200} sx={{ borderRadius: 0 }} />
                        ) : (
                            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
                                {automationRules.map((rule, index) => (
                                    <motion.div
                                        key={rule.id}
                                        initial={{ opacity: 0, x: 10 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        transition={{ delay: index * 0.1 }}
                                    >
                                        <Box
                                            sx={{
                                                p: 2,
                                                backgroundColor: rule.isActive
                                                    ? `${pixelColors.status.online}08`
                                                    : pixelColors.surface.dark,
                                                border: `1px solid ${rule.isActive ? pixelColors.status.online : pixelColors.surface.light}`,
                                                opacity: rule.isActive ? 1 : 0.7,
                                            }}
                                        >
                                            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
                                                <Box>
                                                    <Typography
                                                        sx={{
                                                            fontFamily: '"Inter", sans-serif',
                                                            fontSize: '0.875rem',
                                                            fontWeight: 600,
                                                            color: pixelColors.text.primary,
                                                        }}
                                                    >
                                                        {rule.name}
                                                    </Typography>
                                                    <Typography
                                                        sx={{
                                                            fontFamily: '"Inter", sans-serif',
                                                            fontSize: '0.75rem',
                                                            color: pixelColors.text.secondary,
                                                        }}
                                                    >
                                                        {rule.description}
                                                    </Typography>
                                                </Box>
                                                <PixelSwitch
                                                    checked={rule.isActive}
                                                    onChange={() => handleToggleRule(rule.id)}
                                                    size="small"
                                                    showStatus={false}
                                                />
                                            </Box>
                                            <Box sx={{ display: 'flex', gap: 2, mt: 1.5 }}>
                                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                                    <Schedule sx={{ fontSize: 12, color: pixelColors.text.disabled }} />
                                                    <Typography sx={{ fontSize: '0.625rem', color: pixelColors.text.disabled }}>
                                                        {rule.conditions}
                                                    </Typography>
                                                </Box>
                                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                                    <CheckCircle sx={{ fontSize: 12, color: pixelColors.status.online }} />
                                                    <Typography sx={{ fontSize: '0.625rem', color: pixelColors.text.disabled }}>
                                                        {rule.triggeredCount} triggers
                                                    </Typography>
                                                </Box>
                                            </Box>
                                        </Box>
                                    </motion.div>
                                ))}
                            </Box>
                        )}
                    </PixelCard>
                </Grid>

                {/* AI Suggestions */}
                <Grid item xs={12}>
                    <PixelCard variant="gradient" title="AI SUGGESTIONS" subtitle="Personalized recommendations to save energy">
                        {isLoading ? (
                            <Skeleton variant="rectangular" height={150} sx={{ borderRadius: 0 }} />
                        ) : aiSuggestions.length === 0 ? (
                            <Box sx={{ textAlign: 'center', py: 4 }}>
                                <CheckCircle sx={{ fontSize: 48, color: pixelColors.status.online, mb: 2 }} />
                                <Typography sx={{ color: pixelColors.text.secondary }}>
                                    All suggestions applied! Great job optimizing your home.
                                </Typography>
                            </Box>
                        ) : (
                            <Grid container spacing={2} sx={{ mt: 1 }}>
                                {aiSuggestions.map((suggestion, index) => (
                                    <Grid item xs={12} md={4} key={suggestion.id}>
                                        <motion.div
                                            initial={{ opacity: 0, y: 10 }}
                                            animate={{ opacity: 1, y: 0 }}
                                            transition={{ delay: index * 0.1 }}
                                        >
                                            <Box
                                                sx={{
                                                    p: 2,
                                                    height: '100%',
                                                    backgroundColor: pixelColors.surface.dark,
                                                    border: `1px solid ${pixelColors.surface.light}`,
                                                    display: 'flex',
                                                    flexDirection: 'column',
                                                }}
                                            >
                                                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                                                    <Chip
                                                        label={suggestion.priority.toUpperCase()}
                                                        size="small"
                                                        sx={{
                                                            height: 18,
                                                            borderRadius: 0,
                                                            backgroundColor: `${getPriorityColor(suggestion.priority)}20`,
                                                            color: getPriorityColor(suggestion.priority),
                                                            fontFamily: '"Press Start 2P", sans-serif',
                                                            fontSize: '0.4rem',
                                                        }}
                                                    />
                                                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                                        <TipsAndUpdates sx={{ fontSize: 14, color: pixelColors.status.online }} />
                                                        <Typography
                                                            sx={{
                                                                fontFamily: '"Press Start 2P", sans-serif',
                                                                fontSize: '0.5rem',
                                                                color: pixelColors.status.online,
                                                            }}
                                                        >
                                                            SAVE {suggestion.potentialSavings}%
                                                        </Typography>
                                                    </Box>
                                                </Box>
                                                <Typography
                                                    sx={{
                                                        fontFamily: '"Inter", sans-serif',
                                                        fontSize: '0.875rem',
                                                        fontWeight: 600,
                                                        color: pixelColors.text.primary,
                                                        mb: 0.5,
                                                    }}
                                                >
                                                    {suggestion.title}
                                                </Typography>
                                                <Typography
                                                    sx={{
                                                        fontFamily: '"Inter", sans-serif',
                                                        fontSize: '0.75rem',
                                                        color: pixelColors.text.secondary,
                                                        mb: 2,
                                                        flex: 1,
                                                    }}
                                                >
                                                    {suggestion.description}
                                                </Typography>
                                                <PixelButton
                                                    variant="outline"
                                                    onClick={() => handleApplySuggestion(suggestion.id)}
                                                    fullWidth
                                                >
                                                    APPLY
                                                </PixelButton>
                                            </Box>
                                        </motion.div>
                                    </Grid>
                                ))}
                            </Grid>
                        )}
                    </PixelCard>
                </Grid>
            </Grid>
        </DashboardLayout>
    );
}
