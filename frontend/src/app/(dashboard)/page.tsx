'use client';
import { useState, useEffect } from 'react';
import Card from '@/components/ui/Card';
import UsageChart from '@/components/charts/UsageChart';
import { aiInsights, activeDevices } from '@/lib/data';
import { Zap, Activity, DollarSign, ArrowUpRight, ArrowDownRight, Smartphone, Shield, Wifi, CloudRain, Sun, Info, Thermometer, Battery } from 'lucide-react';
import {
    getDashboardSummary,
    getRealTimeEnergy,
    DashboardSummary,
    RealTimeEnergyResponse,
    getReadingStats,
    getDeviceBreakdown,
    getHourlyPattern,
    ReadingStats,
    DevicePowerSummary,
    HourlyUsage,
    getCurrentUser,
    getAuthToken
} from '@/lib/api';

const iconMap: Record<string, any> = {
    zap: Zap,
    activity: Activity,
    dollar: DollarSign,
    smartphone: Smartphone,
    shield: Shield,
    wifi: Wifi,
    'cloud-rain': CloudRain,
    sun: Sun,
    info: Info,
    thermometer: Thermometer,
    battery: Battery
};

export default function Dashboard() {
    const [userName, setUserName] = useState('User');
    const [summary, setSummary] = useState<DashboardSummary | null>(null);
    const [energy, setEnergy] = useState<RealTimeEnergyResponse | null>(null);
    const [readingStats, setReadingStats] = useState<ReadingStats | null>(null);
    const [deviceBreakdown, setDeviceBreakdown] = useState<DevicePowerSummary[]>([]);
    const [hourlyPattern, setHourlyPattern] = useState<HourlyUsage[]>([]);
    const [loading, setLoading] = useState(true);
    const [useMockData, setUseMockData] = useState(false);
    const [dataSource, setDataSource] = useState<'live' | 'dataset' | 'mock'>('mock');

    useEffect(() => {
        const loadData = async () => {
            try {
                // Try to fetch from HomeC dataset first (no auth required)
                const [stats, devices, hourly] = await Promise.all([
                    getReadingStats(),
                    getDeviceBreakdown(),
                    getHourlyPattern()
                ]);
                setReadingStats(stats);
                setDeviceBreakdown(devices);
                setHourlyPattern(hourly);
                setDataSource('dataset');
            } catch (error) {
                console.log("Dataset not available, falling back to mock data:", error);
                setUseMockData(true);
                setDataSource('mock');
            }
            setLoading(false);
        };

        loadData();

        // Load user info from backend API
        const loadUser = async () => {
            const token = getAuthToken();
            if (token) {
                try {
                    const response = await getCurrentUser();
                    if (response.data.full_name) {
                        setUserName(response.data.full_name);
                    } else if (response.data.email) {
                        setUserName(response.data.email.split('@')[0]);
                    }

                    // Try to fetch dashboard data with auth
                    try {
                        const [summaryRes, energyRes] = await Promise.all([
                            getDashboardSummary(),
                            getRealTimeEnergy()
                        ]);
                        setSummary(summaryRes.data);
                        setEnergy(energyRes.data);
                        setDataSource('live');
                    } catch (error) {
                        console.log("Live API not available:", error);
                    }
                } catch (error) {
                    console.log('Failed to load user:', error);
                }
            }
        };

        loadUser();
    }, []);

    // Convert hourly pattern to chart data
    const chartData = hourlyPattern.length > 0
        ? hourlyPattern.map(h => ({
            name: `${h.hour}:00`,
            consumption: Math.round(h.avg_usage_kw * 1000), // Convert to watts
            solar: Math.round(h.avg_solar_kw * 1000)
        }))
        : [];

    // Get current hour stats from pattern
    const currentHour = new Date().getHours();
    const currentHourData = hourlyPattern.find(h => h.hour === currentHour);

    if (loading) {
        return <div className="p-8 text-center text-secondary">Loading your smart home data...</div>;
    }

    return (
        <div className="space-y-6 pb-20 md:pb-0">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h1 className="text-3xl font-bold mb-1 bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                        {summary?.user.greeting || "Hello"}, {userName}
                    </h1>
                    <p className="text-secondary">
                        {readingStats
                            ? `Analyzing ${readingStats.total_readings.toLocaleString()} data points from your home.`
                            : summary?.summary || "Welcome to your smart dashboard."}
                    </p>
                </div>
                <div className="flex gap-2">
                    <span className={`text-sm font-medium px-3 py-1 rounded-full flex items-center gap-2 ${dataSource === 'dataset' ? 'bg-blue-soft text-blue' :
                        dataSource === 'live' ? 'bg-green-soft text-green animate-pulse' :
                            'bg-orange-soft text-orange'
                        }`}>
                        <span className="w-2 h-2 rounded-full" style={{
                            background: dataSource === 'dataset' ? 'var(--ios-blue)' :
                                dataSource === 'live' ? 'var(--ios-green)' :
                                    'var(--ios-orange)'
                        }}></span>
                        {dataSource === 'dataset' ? 'Dataset Mode' :
                            dataSource === 'live' ? 'Live Mode' : 'Demo Mode'}
                    </span>
                </div>
            </div>

            {/* KPI Cards - Real Data from Dataset */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-6">
                {/* Average Usage */}
                <Card className="flex flex-col gap-2 p-3 md:p-5 hover:scale-[1.02] transition-transform duration-300 cursor-pointer aspect-square md:aspect-auto">
                    <div className="flex justify-between items-start">
                        <div className="p-2 md:p-3 bg-blue-soft rounded-full text-blue">
                            <Zap size={18} className="md:w-6 md:h-6" />
                        </div>
                        {readingStats && (
                            <span className="text-[10px] md:text-xs font-semibold bg-green-soft text-green px-1.5 md:px-2 py-0.5 md:py-1 rounded-full flex items-center gap-0.5">
                                <ArrowDownRight size={10} className="md:w-3 md:h-3" />
                                Efficient
                            </span>
                        )}
                    </div>
                    <div className="mt-auto">
                        <span className="text-secondary text-xs md:text-sm font-medium">Avg. Power</span>
                        <h2 className="text-lg md:text-2xl font-bold">
                            {readingStats ? `${(readingStats.avg_usage_kw * 1000).toFixed(0)} W` : '860 W'}
                        </h2>
                        <p className="text-[10px] md:text-xs text-secondary mt-0.5">
                            Peak: {readingStats ? `${(readingStats.max_usage_kw * 1000).toFixed(0)} W` : '14,715 W'}
                        </p>
                    </div>
                </Card>

                {/* Solar Generation */}
                <Card className="flex flex-col gap-2 p-3 md:p-5 hover:scale-[1.02] transition-transform duration-300 cursor-pointer aspect-square md:aspect-auto">
                    <div className="flex justify-between items-start">
                        <div className="p-2 md:p-3 bg-green-soft rounded-full text-green">
                            <Sun size={18} className="md:w-6 md:h-6" />
                        </div>
                    </div>
                    <div className="mt-auto">
                        <span className="text-secondary text-xs md:text-sm font-medium">Solar</span>
                        <h2 className="text-lg md:text-2xl font-bold">
                            {readingStats ? `${(readingStats.avg_solar_kw * 1000).toFixed(0)} W` : '76 W'}
                        </h2>
                        <p className="text-[10px] md:text-xs text-secondary mt-0.5">Average output</p>
                    </div>
                </Card>

                {/* Temperature */}
                <Card className="flex flex-col gap-2 p-3 md:p-5 hover:scale-[1.02] transition-transform duration-300 cursor-pointer aspect-square md:aspect-auto">
                    <div className="flex justify-between items-start">
                        <div className="p-2 md:p-3 bg-orange-soft rounded-full text-orange">
                            <Thermometer size={18} className="md:w-6 md:h-6" />
                        </div>
                    </div>
                    <div className="mt-auto">
                        <span className="text-secondary text-xs md:text-sm font-medium">Temperature</span>
                        <h2 className="text-lg md:text-2xl font-bold">
                            {readingStats?.avg_temperature ? `${readingStats.avg_temperature.toFixed(1)}°F` : '51°F'}
                        </h2>
                        <p className="text-[10px] md:text-xs text-secondary mt-0.5">Weather data</p>
                    </div>
                </Card>

                {/* Total Readings */}
                <Card className="flex flex-col gap-2 p-3 md:p-5 hover:scale-[1.02] transition-transform duration-300 cursor-pointer aspect-square md:aspect-auto">
                    <div className="flex justify-between items-start">
                        <div className="p-2 md:p-3 bg-indigo-soft rounded-full text-indigo">
                            <Activity size={18} className="md:w-6 md:h-6" />
                        </div>
                    </div>
                    <div className="mt-auto">
                        <span className="text-secondary text-xs md:text-sm font-medium">Data Points</span>
                        <h2 className="text-lg md:text-2xl font-bold">
                            {readingStats ? readingStats.total_readings.toLocaleString() : '503,910'}
                        </h2>
                        <p className="text-[10px] md:text-xs text-secondary mt-0.5 truncate">
                            {readingStats ? `${new Date(readingStats.date_range_start).toLocaleDateString()} - ${new Date(readingStats.date_range_end).toLocaleDateString()}` : 'Historical data'}
                        </p>
                    </div>
                </Card>
            </div>

            {/* Charts & Device Breakdown Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div className="lg:col-span-2 space-y-6">
                    <Card>
                        <h3 className="font-semibold mb-4 text-lg">Hourly Usage Pattern</h3>
                        {chartData.length > 0 ? (
                            <UsageChart data={chartData} />
                        ) : (
                            <UsageChart data={[
                                { name: '0:00', consumption: 650, solar: 0 },
                                { name: '1:00', consumption: 580, solar: 0 },
                                { name: '2:00', consumption: 520, solar: 0 },
                                { name: '3:00', consumption: 490, solar: 0 },
                                { name: '4:00', consumption: 510, solar: 0 },
                                { name: '5:00', consumption: 620, solar: 0 },
                                { name: '6:00', consumption: 780, solar: 20 },
                                { name: '7:00', consumption: 920, solar: 80 },
                                { name: '8:00', consumption: 1050, solar: 180 },
                                { name: '9:00', consumption: 980, solar: 320 },
                                { name: '10:00', consumption: 850, solar: 450 },
                                { name: '11:00', consumption: 780, solar: 520 },
                                { name: '12:00', consumption: 820, solar: 580 },
                                { name: '13:00', consumption: 890, solar: 560 },
                                { name: '14:00', consumption: 920, solar: 490 },
                                { name: '15:00', consumption: 980, solar: 380 },
                                { name: '16:00', consumption: 1100, solar: 240 },
                                { name: '17:00', consumption: 1250, solar: 120 },
                                { name: '18:00', consumption: 1380, solar: 40 },
                                { name: '19:00', consumption: 1420, solar: 0 },
                                { name: '20:00', consumption: 1280, solar: 0 },
                                { name: '21:00', consumption: 1050, solar: 0 },
                                { name: '22:00', consumption: 850, solar: 0 },
                                { name: '23:00', consumption: 720, solar: 0 },
                            ]} />
                        )}
                        <p className="text-xs text-secondary mt-2">
                            {chartData.length > 0
                                ? 'Power consumption (watts) and solar generation by hour of day'
                                : 'Demo data - Start backend for live data'}
                        </p>
                    </Card>

                    <Card>
                        <h3 className="font-semibold mb-4 text-lg">Device Power Breakdown</h3>
                        <div className="space-y-3">
                            {deviceBreakdown.length > 0 ? (
                                deviceBreakdown.slice(0, 8).map((device, idx) => (
                                    <div key={device.device_name} className="flex items-center gap-4">
                                        <div className="w-28 truncate text-sm font-medium">{device.device_name}</div>
                                        <div className="flex-1 h-4 bg-background rounded-full overflow-hidden">
                                            <div
                                                className="h-full rounded-full transition-all duration-500"
                                                style={{
                                                    width: `${Math.min(device.percentage_of_total, 100)}%`,
                                                    background: `hsl(${220 + idx * 20}, 70%, 50%)`
                                                }}
                                            />
                                        </div>
                                        <div className="w-16 text-right text-sm font-semibold">
                                            {device.percentage_of_total.toFixed(1)}%
                                        </div>
                                        <div className="w-20 text-right text-xs text-secondary">
                                            {(device.avg_kw * 1000).toFixed(0)} W
                                        </div>
                                    </div>
                                ))
                            ) : (
                                activeDevices.map(device => (
                                    <div key={device.id} className="flex justify-between items-center p-3 rounded-xl bg-background">
                                        <div className="flex items-center gap-3">
                                            <div className="w-2 h-2 rounded-full" style={{ background: device.status === 'ON' ? 'var(--ios-green)' : 'var(--ios-text-secondary)' }} />
                                            <span className="font-medium">{device.name}</span>
                                        </div>
                                        <span className="text-sm text-secondary">{device.power} W</span>
                                    </div>
                                ))
                            )}
                        </div>
                    </Card>
                </div>

                <div className="space-y-6">
                    <Card className="h-full">
                        <h3 className="font-semibold mb-4 text-lg flex items-center gap-2">
                            <Activity size={20} className="text-purple" />
                            AI Insights
                        </h3>
                        <div className="space-y-4">
                            {readingStats ? (
                                <>
                                    <div className="p-4 rounded-xl bg-background border-l-4" style={{ borderColor: 'var(--ios-blue)' }}>
                                        <div className="flex justify-between mb-1">
                                            <span className="font-semibold text-sm">Energy Analysis</span>
                                        </div>
                                        <p className="text-xs text-secondary leading-relaxed mb-2">
                                            Based on {readingStats.total_readings.toLocaleString()} readings, your average consumption is {(readingStats.avg_usage_kw * 1000).toFixed(0)}W.
                                        </p>
                                        <p className="text-xs font-medium text-primary mt-2">
                                            💡 Furnaces account for ~27% of your power usage
                                        </p>
                                    </div>
                                    <div className="p-4 rounded-xl bg-background border-l-4" style={{ borderColor: 'var(--ios-green)' }}>
                                        <div className="flex justify-between mb-1">
                                            <span className="font-semibold text-sm">Solar Contribution</span>
                                        </div>
                                        <p className="text-xs text-secondary leading-relaxed mb-2">
                                            Your solar panels generate an average of {(readingStats.avg_solar_kw * 1000).toFixed(0)}W, offsetting {((readingStats.avg_solar_kw / readingStats.avg_usage_kw) * 100).toFixed(1)}% of usage.
                                        </p>
                                    </div>
                                    <div className="p-4 rounded-xl bg-background border-l-4" style={{ borderColor: 'var(--ios-orange)' }}>
                                        <div className="flex justify-between mb-1">
                                            <span className="font-semibold text-sm">Weather Impact</span>
                                        </div>
                                        <p className="text-xs text-secondary leading-relaxed mb-2">
                                            With an average temperature of {readingStats.avg_temperature?.toFixed(0)}°F, heating is your primary energy consumer.
                                        </p>
                                    </div>
                                </>
                            ) : (
                                aiInsights.map(insight => (
                                    <div key={insight.id} className="p-4 rounded-xl bg-background border-l-4" style={{ borderColor: insight.type === 'warning' ? 'var(--ios-orange)' : insight.type === 'success' ? 'var(--ios-green)' : 'var(--ios-blue)' }}>
                                        <div className="flex justify-between mb-1">
                                            <span className="font-semibold text-sm">{insight.title}</span>
                                        </div>
                                        <p className="text-xs text-secondary leading-relaxed mb-2">{insight.message}</p>
                                        <span className="text-[10px] text-secondary block text-right">{insight.timestamp}</span>
                                    </div>
                                ))
                            )}
                        </div>
                    </Card>
                </div>
            </div>
        </div>
    );
}
