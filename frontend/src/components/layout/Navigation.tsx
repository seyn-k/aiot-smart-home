'use client';

import { usePathname } from 'next/navigation';
import { Home, Zap, Cpu, Bot, Settings } from 'lucide-react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { useState, useEffect } from 'react';
import { getCurrentUser, getAuthToken } from '@/lib/api';

const mainNavItems = [
    { label: 'Home', icon: Home, path: '/' },
    { label: 'Devices', icon: Cpu, path: '/devices' },
    { label: 'Automation', icon: Bot, path: '/automation' },
    { label: 'Analytics', icon: Zap, path: '/analytics' },
];

export default function Navigation() {
    const pathname = usePathname();
    const [user, setUser] = useState({ name: 'User', initials: 'U' });

    useEffect(() => {
        const loadUser = async () => {
            const token = getAuthToken();
            if (token) {
                try {
                    const response = await getCurrentUser();
                    const name = response.data.full_name || response.data.email?.split('@')[0] || 'User';
                    const initials = name
                        .split(' ')
                        .map((n: string) => n[0])
                        .join('')
                        .substring(0, 2)
                        .toUpperCase();
                    setUser({ name, initials });
                } catch (error) {
                    console.log('Failed to load user:', error);
                    setUser({ name: 'User', initials: 'U' });
                }
            }
        };

        loadUser();
    }, []);

    return (
        <>
            {/* Desktop Sidebar */}
            <nav className="hidden md:flex flex-col w-64 h-screen fixed left-0 top-0 bottom-0 bg-surface border-r border-divider z-50">
                <div className="mb-8 px-6 py-6">
                    <h1 className="text-2xl font-bold bg-gradient-to-r from-blue to-teal bg-clip-text text-transparent">
                        AIoT Home
                    </h1>
                </div>

                {/* Main Navigation */}
                <div className="flex flex-col gap-2 px-3 flex-1">
                    {mainNavItems.map((item) => {
                        const isActive = pathname === item.path;
                        const Icon = item.icon;
                        return (
                            <Link key={item.path} href={item.path}>
                                <div className={`nav-item ${isActive ? "bg-blue text-white shadow-md font-semibold" : "text-secondary hover:bg-background hover:text-primary"}`}>
                                    <div className="nav-icon-container">
                                        <Icon size={20} />
                                    </div>
                                    <span className="font-medium text-sm">{item.label}</span>
                                </div>
                            </Link>
                        );
                    })}
                </div>

                {/* Bottom Section: User & Settings */}
                <div className="p-4 border-t border-divider bg-surface-secondary/30">
                    <div className="flex items-center gap-3 mb-4 px-2">
                        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-bold shadow-sm ring-2 ring-white/20">
                            {user.initials}
                        </div>
                        <div className="flex flex-col">
                            <p className="font-semibold text-sm text-primary">{user.name}</p>
                            <p className="text-[11px] text-secondary">Premium User</p>
                        </div>
                    </div>

                    <Link href="/settings">
                        <div className={`nav-item ${pathname === '/settings' ? "bg-blue text-white shadow-md font-semibold" : "text-secondary hover:bg-background hover:text-primary"}`}>
                            <div className="nav-icon-container">
                                <Settings size={20} />
                            </div>
                            <span className="font-medium text-sm">Settings</span>
                        </div>
                    </Link>
                </div>
            </nav>

            {/* Mobile Tab Bar */}
            <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-surface border-t border-divider pb-[env(safe-area-inset-bottom)] z-50 glass">
                <div className="flex justify-around items-center h-[var(--tab-bar-height)] pb-2">
                    {[...mainNavItems, { label: 'Settings', icon: Settings, path: '/settings' }].map((item) => {
                        const isActive = pathname === item.path;
                        const Icon = item.icon;
                        return (
                            <Link key={item.path} href={item.path} className="flex-1">
                                <div className="flex flex-col items-center justify-center gap-1 h-full pt-2">
                                    <motion.div
                                        animate={{ scale: isActive ? 1.1 : 1 }}
                                        transition={{ type: 'spring', stiffness: 300, damping: 20 }}
                                    >
                                        <Icon
                                            size={24}
                                            color={isActive ? 'var(--ios-blue)' : 'var(--ios-text-secondary)'}
                                            strokeWidth={isActive ? 2.5 : 2}
                                        />
                                    </motion.div>
                                    <span className={`text-[10px] font-medium transition-colors ${isActive ? "text-blue" : "text-secondary"}`}>
                                        {item.label}
                                    </span>
                                </div>
                            </Link>
                        );
                    })}
                </div>
            </nav>
        </>
    );
}
