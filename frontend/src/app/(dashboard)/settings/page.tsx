'use client';
import Card from '@/components/ui/Card';
import Switch from '@/components/ui/Switch';
import Button from '@/components/ui/Button';
import { useTheme } from '@/components/ThemeProvider';
import { Bell, Moon, LogOut, ChevronRight } from 'lucide-react';
import { useState, useEffect } from 'react';
import { logout, getCurrentUser, getAuthToken } from '@/lib/api';
import { useRouter } from 'next/navigation';

export default function SettingsPage() {
    const { theme, toggleTheme } = useTheme();
    const router = useRouter();
    const [notifications, setNotifications] = useState(true);
    const [user, setUser] = useState({ name: 'User', email: 'user@example.com', initials: 'U' });

    useEffect(() => {
        const loadUser = async () => {
            const token = getAuthToken();
            if (token) {
                try {
                    const response = await getCurrentUser();
                    const name = response.data.full_name || 'User';
                    const email = response.data.email || 'user@example.com';
                    const initials = name
                        .split(' ')
                        .map((n: string) => n[0])
                        .join('')
                        .substring(0, 2)
                        .toUpperCase();
                    setUser({ name, email, initials });
                } catch (error) {
                    console.log('Failed to load user:', error);
                }
            }
        };

        loadUser();
    }, []);

    const handleLogout = async () => {
        await logout();
        router.push('/login');
    };

    return (
        <div className="space-y-6 max-w-2xl mx-auto pb-20 md:pb-0">
            <div className="px-1">
                <h1 className="text-3xl font-bold mb-1">Settings</h1>
                <p className="text-secondary">App Preferences</p>
            </div>

            <Card
                className="flex items-center gap-4 bg-surface hover:bg-surface-secondary transition-colors cursor-pointer group"
                onClick={() => router.push('/settings/profile')}
            >
                <div className="w-16 h-16 rounded-full bg-gray-soft flex items-center justify-center text-gray text-2xl font-bold group-hover:scale-105 transition-transform uppercase">
                    {user.initials}
                </div>
                <div className="flex-1">
                    <h2 className="font-semibold text-lg">{user.name}</h2>
                    <p className="text-secondary text-sm">{user.email}</p>
                </div>
                <Button variant="ghost" className="!p-2">
                    <ChevronRight className="text-secondary" />
                </Button>
            </Card>

            <div className="space-y-3">
                <h2 className="text-xs font-bold text-secondary uppercase pl-4 tracking-wider opacity-80">Preferences</h2>
                <Card className="space-y-0 !p-0 overflow-hidden divide-y divide-gray-200 dark:divide-gray-800 border border-divider">

                    <div className="flex justify-between items-center p-4 hover:bg-background/50 transition-colors">
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-lg bg-indigo-soft text-indigo">
                                <Moon size={20} />
                            </div>
                            <span className="font-medium">Dark Mode</span>
                        </div>
                        <Switch checked={theme === 'dark'} onChange={toggleTheme} />
                    </div>

                    <div className="flex justify-between items-center p-4 hover:bg-background/50 transition-colors">
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-lg bg-red-soft text-red">
                                <Bell size={20} />
                            </div>
                            <span className="font-medium">Notifications</span>
                        </div>
                        <Switch checked={notifications} onChange={setNotifications} />
                    </div>
                </Card>
            </div>

            <div className="pt-4">
                <Button
                    variant="danger"
                    className="!bg-surface !text-red shadow-sm hover:!bg-red hover:!text-white transition-colors flex items-center justify-center gap-2 py-3 w-full md:w-auto md:px-12 mx-auto md:mx-0 font-semibold border border-transparent hover:border-red"
                    onClick={handleLogout}
                >
                    <LogOut size={20} /> Log Out
                </Button>
            </div>
        </div>
    );
}
