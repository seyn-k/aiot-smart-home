'use client';
import { useState, useEffect } from 'react';
import Card from '@/components/ui/Card';
import Switch from '@/components/ui/Switch';
import { Power, Plus, Zap, Activity, TrendingUp, Loader } from 'lucide-react';
import Button from '@/components/ui/Button';
import { getDeviceBreakdown, DevicePowerSummary } from '@/lib/api';

// Device icons mapping
const deviceIcons: Record<string, string> = {
    'Dishwasher': '🍽️',
    'Furnace 1': '🔥',
    'Furnace 2': '🔥',
    'Home Office': '💻',
    'Fridge': '🧊',
    'Wine Cellar': '🍷',
    'Garage Door': '🚗',
    'Kitchen 12': '🍳',
    'Kitchen 14': '🍳',
    'Kitchen 38': '🍳',
    'Barn': '🏠',
    'Well': '💧',
    'Microwave': '📻',
    'Living Room': '🛋️',
};

// Device categories
const deviceCategories: Record<string, string> = {
    'Dishwasher': 'Kitchen',
    'Furnace 1': 'HVAC',
    'Furnace 2': 'HVAC',
    'Home Office': 'Electronics',
    'Fridge': 'Kitchen',
    'Wine Cellar': 'Storage',
    'Garage Door': 'Outdoor',
    'Kitchen 12': 'Kitchen',
    'Kitchen 14': 'Kitchen',
    'Kitchen 38': 'Kitchen',
    'Barn': 'Outdoor',
    'Well': 'Utilities',
    'Microwave': 'Kitchen',
    'Living Room': 'Living',
};

export default function DevicesPage() {
    const [deviceBreakdown, setDeviceBreakdown] = useState<DevicePowerSummary[]>([]);
    const [loading, setLoading] = useState(true);
    const [deviceStates, setDeviceStates] = useState<Record<string, boolean>>({});
    const [filter, setFilter] = useState<'all' | 'active' | 'hvac' | 'kitchen'>('all');

    useEffect(() => {
        const loadDevices = async () => {
            try {
                const devices = await getDeviceBreakdown();
                setDeviceBreakdown(devices);
                // Initialize device states - simulate some as ON based on power usage
                const states: Record<string, boolean> = {};
                devices.forEach(d => {
                    states[d.device_name] = d.avg_kw > 0.05; // Devices with >50W average are "ON"
                });
                setDeviceStates(states);
            } catch (error) {
                console.error("Failed to load devices:", error);
            } finally {
                setLoading(false);
            }
        };
        loadDevices();
    }, []);

    const toggleDevice = (deviceName: string) => {
        setDeviceStates(prev => ({
            ...prev,
            [deviceName]: !prev[deviceName]
        }));
    };

    // Filter devices
    const filteredDevices = deviceBreakdown.filter(d => {
        if (filter === 'all') return true;
        if (filter === 'active') return deviceStates[d.device_name];
        if (filter === 'hvac') return deviceCategories[d.device_name] === 'HVAC';
        if (filter === 'kitchen') return deviceCategories[d.device_name] === 'Kitchen';
        return true;
    });

    // Calculate totals
    const totalPower = deviceBreakdown.reduce((sum, d) => sum + (deviceStates[d.device_name] ? d.avg_kw * 1000 : 0), 0);
    const activeCount = Object.values(deviceStates).filter(Boolean).length;

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <Loader className="animate-spin text-blue" size={32} />
                <span className="ml-2 text-secondary">Loading devices from dataset...</span>
            </div>
        );
    }

    return (
        <div className="space-y-6 pb-20 md:pb-0">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                <div>
                    <h1 className="text-3xl font-bold mb-1 bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                        Devices
                    </h1>
                    <p className="text-secondary">
                        {deviceBreakdown.length} devices from your HomeC dataset
                    </p>
                </div>
                <div className="flex gap-2">
                    <span className="text-sm font-medium px-3 py-1 bg-blue-soft text-blue rounded-full flex items-center gap-2">
                        <Activity size={14} />
                        {activeCount} Active
                    </span>
                    <span className="text-sm font-medium px-3 py-1 bg-yellow-soft text-yellow rounded-full flex items-center gap-2">
                        <Zap size={14} />
                        {totalPower.toFixed(0)} W
                    </span>
                </div>
            </div>

            {/* Filter Tabs */}
            <div className="flex bg-surface-secondary p-1 rounded-xl w-fit">
                {[
                    { key: 'all', label: 'All' },
                    { key: 'active', label: 'Active' },
                    { key: 'hvac', label: 'HVAC' },
                    { key: 'kitchen', label: 'Kitchen' },
                ].map((f) => (
                    <button
                        key={f.key}
                        onClick={() => setFilter(f.key as any)}
                        className={`px-4 py-1.5 text-sm font-medium rounded-lg transition-all ${filter === f.key
                                ? 'bg-surface shadow-sm text-primary'
                                : 'text-secondary hover:text-primary'
                            }`}
                    >
                        {f.label}
                    </button>
                ))}
            </div>

            {/* Device Grid */}
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
                {filteredDevices.map(device => {
                    const isOn = deviceStates[device.device_name] ?? false;
                    const icon = deviceIcons[device.device_name] || '⚡';
                    const category = deviceCategories[device.device_name] || 'Other';
                    const powerWatts = device.avg_kw * 1000;

                    return (
                        <Card
                            key={device.device_name}
                            className={`flex flex-col justify-between aspect-[4/5] transition-all duration-300 group cursor-pointer hover:scale-[1.02] ${isOn
                                    ? 'bg-surface ring-2 ring-green/20'
                                    : 'bg-background border border-divider shadow-none'
                                }`}
                            style={{ opacity: isOn ? 1 : 0.8 }}
                        >
                            <div className="flex justify-between items-start">
                                <div className={`text-3xl p-3 rounded-full transition-colors ${isOn
                                        ? 'bg-gradient-to-br from-yellow-soft to-orange-soft'
                                        : 'bg-gray-soft group-hover:bg-gray-soft/80'
                                    }`}>
                                    {icon}
                                </div>
                                <Switch checked={isOn} onChange={() => toggleDevice(device.device_name)} />
                            </div>

                            <div className="mt-auto">
                                <span className="text-[10px] uppercase tracking-wide text-secondary font-medium">
                                    {category}
                                </span>
                                <h3 className="font-semibold text-lg leading-tight mb-2">
                                    {device.device_name}
                                </h3>
                                <div className="flex items-center justify-between text-sm">
                                    <span className="text-secondary">
                                        {isOn ? `${powerWatts.toFixed(0)} W` : 'Off'}
                                    </span>
                                    <div className="flex items-center gap-1">
                                        {isOn && (
                                            <>
                                                <span className="w-2 h-2 rounded-full animate-pulse"
                                                    style={{ background: 'var(--ios-green)', boxShadow: '0 0 8px var(--ios-green)' }}
                                                />
                                                <span className="text-xs text-green font-medium">
                                                    {device.percentage_of_total.toFixed(1)}%
                                                </span>
                                            </>
                                        )}
                                    </div>
                                </div>

                                {/* Power Usage Bar */}
                                <div className="mt-2 h-1.5 bg-surface-secondary rounded-full overflow-hidden">
                                    <div
                                        className="h-full rounded-full transition-all duration-500"
                                        style={{
                                            width: `${Math.min(device.percentage_of_total * 5, 100)}%`,
                                            backgroundColor: isOn ? 'var(--ios-green)' : 'var(--ios-gray)'
                                        }}
                                    />
                                </div>
                            </div>
                        </Card>
                    );
                })}
            </div>

            {/* Summary Card */}
            <Card className="bg-gradient-to-r from-blue-soft/50 to-indigo-soft/50">
                <div className="flex flex-col md:flex-row justify-between items-center gap-4">
                    <div className="flex items-center gap-4">
                        <div className="p-4 bg-blue rounded-full text-white">
                            <TrendingUp size={24} />
                        </div>
                        <div>
                            <h3 className="font-semibold text-lg">Power Distribution</h3>
                            <p className="text-sm text-secondary">
                                HVAC (Furnaces) consume {
                                    deviceBreakdown
                                        .filter(d => d.device_name.includes('Furnace'))
                                        .reduce((sum, d) => sum + d.percentage_of_total, 0)
                                        .toFixed(1)
                                }% of total power
                            </p>
                        </div>
                    </div>
                    <div className="flex gap-4 text-center">
                        <div>
                            <div className="text-2xl font-bold text-blue">{deviceBreakdown.length}</div>
                            <div className="text-xs text-secondary">Devices</div>
                        </div>
                        <div>
                            <div className="text-2xl font-bold text-green">{activeCount}</div>
                            <div className="text-xs text-secondary">Active</div>
                        </div>
                        <div>
                            <div className="text-2xl font-bold text-yellow">{totalPower.toFixed(0)}</div>
                            <div className="text-xs text-secondary">Watts</div>
                        </div>
                    </div>
                </div>
            </Card>
        </div>
    );
}
