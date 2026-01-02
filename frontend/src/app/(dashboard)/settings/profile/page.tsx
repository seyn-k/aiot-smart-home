'use client';
import Card from '@/components/ui/Card';
import Button from '@/components/ui/Button';
import { ArrowLeft, User, Mail, Phone, MapPin, Camera, Save, Lock } from 'lucide-react';
import { useState, useEffect } from 'react';
import { getCurrentUser, getAuthToken, updateProfile } from '@/lib/api';
import { useRouter } from 'next/navigation';

export default function ProfilePage() {
    const router = useRouter();
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [user, setUser] = useState({
        full_name: '',
        email: '',
        phone: '',
        timezone: 'America/New_York',
        initials: 'U'
    });

    useEffect(() => {
        const loadUser = async () => {
            const token = getAuthToken();
            if (token) {
                try {
                    const response = await getCurrentUser();
                    const data = response.data;
                    const name = data.full_name || 'User';
                    const initials = name
                        .split(' ')
                        .map((n: string) => n[0])
                        .join('')
                        .substring(0, 2)
                        .toUpperCase();
                    setUser({
                        full_name: data.full_name || '',
                        email: data.email || '',
                        phone: data.phone || '',
                        timezone: data.timezone || 'America/New_York',
                        initials
                    });
                } catch (error) {
                    console.log('Failed to load user:', error);
                }
            }
            setLoading(false);
        };

        loadUser();
    }, []);

    const handleSave = async () => {
        setSaving(true);
        try {
            await updateProfile({
                full_name: user.full_name,
                phone: user.phone,
                timezone: user.timezone
            });
            // Force reload to update Navbar
            window.location.href = '/settings';
        } catch (error) {
            console.error('Failed to update profile:', error);
            setSaving(false);
            alert('Failed to update profile. Please try again.');
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-[50vh]">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
            </div>
        );
    }

    return (
        <div className="max-w-2xl mx-auto pb-24 md:pb-10 pt-4 px-4 space-y-8 animate-fade-in">
            {/* Header */}
            <div className="flex items-center gap-4">
                <Button
                    variant="ghost"
                    className="!p-2 hover:bg-white/10 rounded-full transition-colors text-white"
                    onClick={() => router.back()}
                >
                    <ArrowLeft size={24} />
                </Button>
                <div>
                    <h1 className="text-3xl font-bold text-white">
                        Edit Profile
                    </h1>
                    <p className="text-gray-400 text-sm">Update your personal preferences</p>
                </div>
            </div>

            {/* Profile Card */}
            <div className="relative group">
                <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl blur opacity-25 group-hover:opacity-40 transition duration-1000 group-hover:duration-200"></div>

                <Card className="relative flex flex-col items-center py-10 border border-white/10 shadow-2xl backdrop-blur-md bg-black/40">
                    <div className="relative mb-6">
                        <div className="w-28 h-28 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-4xl font-bold shadow-xl ring-4 ring-black/50">
                            {user.initials}
                        </div>
                        <button className="absolute bottom-0 right-0 p-2.5 rounded-full bg-gray-800 text-white border border-gray-700 shadow-lg hover:scale-110 active:scale-95 transition-all duration-200 group/btn">
                            <Camera size={18} className="group-hover/btn:text-blue-400 transition-colors" />
                        </button>
                    </div>
                    <h2 className="text-xl font-bold text-white">{user.full_name || 'Your Name'}</h2>
                    <p className="text-gray-400 font-medium">{user.email}</p>
                </Card>
            </div>

            {/* Form Section */}
            <Card className="space-y-8 p-8" style={{ backgroundColor: 'rgba(0,0,0,0.4)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255,255,255,0.1)' }}>
                <div>
                    <h3 className="text-lg font-semibold flex items-center gap-2 mb-6 text-white">
                        <span className="w-1 h-6 bg-blue-500 rounded-full" style={{ backgroundColor: '#007AFF' }}></span>
                        Personal Information
                    </h3>

                    <div className="space-y-6">
                        {/* Full Name */}
                        <div className="group">
                            <label className="block text-xs font-bold text-secondary uppercase tracking-widest mb-2 ml-1" style={{ color: '#8E8E93' }}>
                                Full Name
                            </label>
                            <div style={{ position: 'relative' }}>
                                <div style={{ position: 'absolute', top: 0, bottom: 0, left: 0, paddingLeft: '16px', display: 'flex', alignItems: 'center', pointerEvents: 'none' }}>
                                    <User size={20} color="#8E8E93" />
                                </div>
                                <input
                                    type="text"
                                    value={user.full_name}
                                    onChange={(e) => setUser({ ...user, full_name: e.target.value })}
                                    className="w-full text-lg"
                                    style={{
                                        width: '100%',
                                        paddingLeft: '48px',
                                        paddingRight: '16px',
                                        paddingTop: '16px',
                                        paddingBottom: '16px',
                                        backgroundColor: 'rgba(255,255,255,0.08)',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: '12px',
                                        color: 'white',
                                        outline: 'none'
                                    }}
                                    placeholder="Enter your full name"
                                />
                            </div>
                        </div>

                        {/* Email */}
                        <div className="group opacity-75">
                            <label className="block text-xs font-bold text-secondary uppercase tracking-widest mb-2 ml-1" style={{ color: '#8E8E93' }}>
                                Email Address
                            </label>
                            <div style={{ position: 'relative' }}>
                                <div style={{ position: 'absolute', top: 0, bottom: 0, left: 0, paddingLeft: '16px', display: 'flex', alignItems: 'center', pointerEvents: 'none' }}>
                                    <Mail size={20} color="#8E8E93" />
                                </div>
                                <input
                                    type="email"
                                    value={user.email}
                                    className="w-full text-lg"
                                    style={{
                                        width: '100%',
                                        paddingLeft: '48px',
                                        paddingRight: '110px',
                                        paddingTop: '16px',
                                        paddingBottom: '16px',
                                        backgroundColor: 'rgba(255,255,255,0.05)',
                                        border: '1px solid transparent',
                                        borderRadius: '12px',
                                        color: 'rgba(255,255,255,0.6)',
                                        cursor: 'not-allowed'
                                    }}
                                    disabled
                                />
                                <div style={{ position: 'absolute', top: 0, bottom: 0, right: '16px', display: 'flex', alignItems: 'center', pointerEvents: 'none' }}>
                                    <div className="flex items-center gap-1 px-3 py-1 rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.1)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                                        <Lock size={12} color="#8E8E93" />
                                        <span className="text-xs font-medium" style={{ color: '#8E8E93' }}>Read-only</span>
                                    </div>
                                </div>
                            </div>
                        </div>

                        {/* Phone */}
                        <div className="group">
                            <label className="block text-xs font-bold text-secondary uppercase tracking-widest mb-2 ml-1" style={{ color: '#8E8E93' }}>
                                Phone Number
                            </label>
                            <div style={{ position: 'relative' }}>
                                <div style={{ position: 'absolute', top: 0, bottom: 0, left: 0, paddingLeft: '16px', display: 'flex', alignItems: 'center', pointerEvents: 'none' }}>
                                    <Phone size={20} color="#8E8E93" />
                                </div>
                                <input
                                    type="tel"
                                    value={user.phone}
                                    onChange={(e) => setUser({ ...user, phone: e.target.value })}
                                    className="w-full text-lg"
                                    style={{
                                        width: '100%',
                                        paddingLeft: '48px',
                                        paddingRight: '16px',
                                        paddingTop: '16px',
                                        paddingBottom: '16px',
                                        backgroundColor: 'rgba(255,255,255,0.08)',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: '12px',
                                        color: 'white',
                                        outline: 'none'
                                    }}
                                    placeholder="+1 (555) 000-0000"
                                />
                            </div>
                        </div>

                        {/* Timezone */}
                        <div className="group">
                            <label className="block text-xs font-bold text-secondary uppercase tracking-widest mb-2 ml-1" style={{ color: '#8E8E93' }}>
                                Timezone
                            </label>
                            <div style={{ position: 'relative' }}>
                                <div style={{ position: 'absolute', top: 0, bottom: 0, left: 0, paddingLeft: '16px', display: 'flex', alignItems: 'center', pointerEvents: 'none' }}>
                                    <MapPin size={20} color="#8E8E93" />
                                </div>
                                <select
                                    value={user.timezone}
                                    onChange={(e) => setUser({ ...user, timezone: e.target.value })}
                                    className="w-full text-lg cursor-pointer"
                                    style={{
                                        width: '100%',
                                        paddingLeft: '48px',
                                        paddingRight: '40px',
                                        paddingTop: '16px',
                                        paddingBottom: '16px',
                                        backgroundColor: 'rgba(255,255,255,0.08)',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: '12px',
                                        color: 'white',
                                        outline: 'none',
                                        appearance: 'none',
                                        WebkitAppearance: 'none',
                                        MozAppearance: 'none'
                                    }}
                                >
                                    <option value="America/New_York" style={{ backgroundColor: '#1C1C1E' }}>Eastern Time (ET)</option>
                                    <option value="America/Chicago" style={{ backgroundColor: '#1C1C1E' }}>Central Time (CT)</option>
                                    <option value="America/Denver" style={{ backgroundColor: '#1C1C1E' }}>Mountain Time (MT)</option>
                                    <option value="America/Los_Angeles" style={{ backgroundColor: '#1C1C1E' }}>Pacific Time (PT)</option>
                                    <option value="Europe/London" style={{ backgroundColor: '#1C1C1E' }}>London (GMT)</option>
                                    <option value="Europe/Paris" style={{ backgroundColor: '#1C1C1E' }}>Paris (CET)</option>
                                    <option value="Asia/Kolkata" style={{ backgroundColor: '#1C1C1E' }}>India (IST)</option>
                                    <option value="Asia/Tokyo" style={{ backgroundColor: '#1C1C1E' }}>Tokyo (JST)</option>
                                    <option value="Australia/Sydney" style={{ backgroundColor: '#1C1C1E' }}>Sydney (AEST)</option>
                                </select>
                                <div style={{ position: 'absolute', top: 0, bottom: 0, right: '16px', display: 'flex', alignItems: 'center', pointerEvents: 'none' }}>
                                    <svg width="12" height="12" viewBox="0 0 12 12" fill="none" xmlns="http://www.w3.org/2000/svg">
                                        <path d="M2.5 4.5L6 8L9.5 4.5" stroke="#8E8E93" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                    </svg>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </Card>

            {/* Action Buttons */}
            <div className="flex items-center gap-4 pt-4">
                <Button
                    variant="ghost"
                    className="flex-1 py-4 text-gray-400 hover:text-white hover:bg-white/5 border border-transparent hover:border-white/10"
                    onClick={() => router.back()}
                >
                    Cancel
                </Button>
                <Button
                    variant="primary"
                    className="flex-[2] py-4 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 shadow-lg shadow-blue-900/20 text-white font-semibold rounded-xl transition-all duration-200 active:scale-[0.98]"
                    onClick={handleSave}
                    disabled={saving}
                >
                    {saving ? (
                        <div className="flex items-center gap-2">
                            <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                            <span>Saving Changes...</span>
                        </div>
                    ) : (
                        <div className="flex items-center gap-2">
                            <Save size={18} />
                            <span>Save Changes</span>
                        </div>
                    )}
                </Button>
            </div>
        </div>
    );
}
