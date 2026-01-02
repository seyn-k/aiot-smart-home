'use client';
import { useState, useEffect } from 'react';
import Card from '@/components/ui/Card';
import UsageChart from '@/components/charts/UsageChart';
import { mockUsageData } from '@/lib/data';
import {
    Thermometer,
    Sun,
    CloudRain,
    Wind,
    TrendingUp,
    TrendingDown,
    Zap,
    Activity
} from 'lucide-react';
import {
    getReadingStats,
    getDeviceBreakdown,
    getHourlyPattern,
    getDailyUsage,
    getWeatherCorrelation,
    getSolarPerformance,
    ReadingStats,
    DevicePowerSummary,
    HourlyUsage,
    DailyUsage,
    WeatherCorrelation,
    SolarPerformance
} from '@/lib/api';

// Mock data for when API is not available
const mockStats: ReadingStats = {
    total_readings: 503910,
    date_range_start: '2016-01-01',
    date_range_end: '2016-07-01',
    avg_usage_kw: 0.859,
    max_usage_kw: 14.715,
    avg_solar_kw: 0.076,
    avg_temperature: 50.7
};

const mockDeviceBreakdown: DevicePowerSummary[] = [
    { device_name: 'Furnace 1', total_kwh: 1250, avg_kw: 0.234, max_kw: 2.8, percentage_of_total: 27.2 },
    { device_name: 'Furnace 2', total_kwh: 980, avg_kw: 0.183, max_kw: 2.5, percentage_of_total: 21.3 },
    { device_name: 'Home Office', total_kwh: 420, avg_kw: 0.078, max_kw: 0.8, percentage_of_total: 9.1 },
    { device_name: 'Kitchen', total_kwh: 380, avg_kw: 0.071, max_kw: 1.2, percentage_of_total: 8.3 },
    { device_name: 'Living Room', total_kwh: 320, avg_kw: 0.060, max_kw: 0.6, percentage_of_total: 7.0 },
    { device_name: 'Fridge', total_kwh: 280, avg_kw: 0.052, max_kw: 0.3, percentage_of_total: 6.1 },
    { device_name: 'Dishwasher', total_kwh: 190, avg_kw: 0.035, max_kw: 1.8, percentage_of_total: 4.1 },
    { device_name: 'Wine Cellar', total_kwh: 150, avg_kw: 0.028, max_kw: 0.2, percentage_of_total: 3.3 },
];

const mockSolarPerformance: SolarPerformance[] = [
    { hour: 0, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 1, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 2, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 3, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 4, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 5, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 6, avg_solar_kw: 0.02, max_solar_kw: 0.08, avg_cloud_cover: 45 },
    { hour: 7, avg_solar_kw: 0.08, max_solar_kw: 0.25, avg_cloud_cover: 40 },
    { hour: 8, avg_solar_kw: 0.18, max_solar_kw: 0.45, avg_cloud_cover: 35 },
    { hour: 9, avg_solar_kw: 0.32, max_solar_kw: 0.65, avg_cloud_cover: 30 },
    { hour: 10, avg_solar_kw: 0.45, max_solar_kw: 0.85, avg_cloud_cover: 25 },
    { hour: 11, avg_solar_kw: 0.52, max_solar_kw: 0.95, avg_cloud_cover: 22 },
    { hour: 12, avg_solar_kw: 0.58, max_solar_kw: 1.0, avg_cloud_cover: 20 },
    { hour: 13, avg_solar_kw: 0.56, max_solar_kw: 0.98, avg_cloud_cover: 22 },
    { hour: 14, avg_solar_kw: 0.49, max_solar_kw: 0.90, avg_cloud_cover: 25 },
    { hour: 15, avg_solar_kw: 0.38, max_solar_kw: 0.75, avg_cloud_cover: 30 },
    { hour: 16, avg_solar_kw: 0.24, max_solar_kw: 0.55, avg_cloud_cover: 35 },
    { hour: 17, avg_solar_kw: 0.12, max_solar_kw: 0.35, avg_cloud_cover: 40 },
    { hour: 18, avg_solar_kw: 0.04, max_solar_kw: 0.15, avg_cloud_cover: 50 },
    { hour: 19, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 20, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 21, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 22, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
    { hour: 23, avg_solar_kw: 0, max_solar_kw: 0, avg_cloud_cover: null },
];

const mockWeatherCorrelation: WeatherCorrelation[] = [
    { temperature_range: 'Below 30°F', avg_usage_kw: 1.45, avg_heating_kw: 0.85, readings_count: 85420 },
    { temperature_range: '30-50°F', avg_usage_kw: 1.12, avg_heating_kw: 0.52, readings_count: 156780 },
    { temperature_range: '50-70°F', avg_usage_kw: 0.68, avg_heating_kw: 0.12, readings_count: 189540 },
    { temperature_range: 'Above 70°F', avg_usage_kw: 0.75, avg_heating_kw: 0.02, readings_count: 72170 },
];

export default function AnalyticsPage() {
    const [period, setPeriod] = useState<'daily' | 'weekly' | 'monthly'>('weekly');
    const [loading, setLoading] = useState(true);
    const [useMockData, setUseMockData] = useState(false);
    const [stats, setStats] = useState<ReadingStats | null>(null);
    const [deviceBreakdown, setDeviceBreakdown] = useState<DevicePowerSummary[]>([]);
    const [hourlyPattern, setHourlyPattern] = useState<HourlyUsage[]>([]);
    const [dailyUsage, setDailyUsage] = useState<DailyUsage[]>([]);
    const [weatherCorrelation, setWeatherCorrelation] = useState<WeatherCorrelation[]>([]);
    const [solarPerformance, setSolarPerformance] = useState<SolarPerformance[]>([]);

    useEffect(() => {
        const loadData = async () => {
            try {
                const [statsRes, devicesRes, hourlyRes, dailyRes, weatherRes, solarRes] = await Promise.all([
                    getReadingStats(),
                    getDeviceBreakdown(),
                    getHourlyPattern(),
                    getDailyUsage(7),
                    getWeatherCorrelation(),
                    getSolarPerformance()
                ]);
                setStats(statsRes);
                setDeviceBreakdown(devicesRes);
                setHourlyPattern(hourlyRes);
                setDailyUsage(dailyRes);
                setWeatherCorrelation(weatherRes);
                setSolarPerformance(solarRes);
            } catch (error) {
                console.log("API not available, using mock data:", error);
                setUseMockData(true);
                setStats(mockStats);
                setDeviceBreakdown(mockDeviceBreakdown);
                setSolarPerformance(mockSolarPerformance);
                setWeatherCorrelation(mockWeatherCorrelation);
            } finally {
                setLoading(false);
            }
        };
        loadData();
    }, []);

    // Convert hourly pattern to chart data
    const chartData = hourlyPattern.length > 0
        ? hourlyPattern.map(h => ({
            name: `${h.hour}:00`,
            consumption: Math.round(h.avg_usage_kw * 1000),
            solar: Math.round(h.avg_solar_kw * 1000)
        }))
        : mockUsageData;

    // Calculate total daily usage
    const totalDailyKwh = dailyUsage.reduce((sum, d) => sum + d.total_usage_kwh, 0);

    // Use solar performance data (API or mock)
    const solarData = solarPerformance.length > 0 ? solarPerformance : mockSolarPerformance;
    const deviceData = deviceBreakdown.length > 0 ? deviceBreakdown : mockDeviceBreakdown;
    const weatherData = weatherCorrelation.length > 0 ? weatherCorrelation : mockWeatherCorrelation;

    // Calculate device breakdown colors
    const deviceColors = [
        'var(--ios-blue)',
        'var(--ios-red)',
        'var(--ios-yellow)',
        'var(--ios-green)',
        'var(--ios-purple)',
        'var(--ios-indigo)',
        'var(--ios-teal)',
        'var(--ios-orange)',
    ];

    if (loading) {
        return <div className="p-8 text-center text-secondary">Loading analytics data...</div>;
    }

    return (
        <div className="space-y-6 pb-20 md:pb-0">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                <div>
                    <h1 className="text-3xl font-bold mb-1 bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                        Analytics
                    </h1>
                    <p className="text-secondary">
                        {stats
                            ? `Analyzing ${stats.total_readings.toLocaleString()} readings from your HomeC dataset.`
                            : 'Deep dive into your consumption.'}
                    </p>
                </div>
                <div className="flex gap-2 items-center">
                    <span className={`text-sm font-medium px-3 py-1 rounded-full flex items-center gap-2 ${useMockData ? 'bg-orange-soft text-orange' : 'bg-blue-soft text-blue'}`}>
                        <Activity size={14} />
                        {useMockData ? 'Demo Data' : 'Real Dataset'}
                    </span>
                </div>
            </div>

            {/* Stats Overview */}
            {stats && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <Card className="text-center p-4">
                        <Zap className="mx-auto mb-2 text-blue" size={24} />
                        <div className="text-2xl font-bold">{(stats.avg_usage_kw * 1000).toFixed(0)} W</div>
                        <div className="text-xs text-secondary">Average Power</div>
                    </Card>
                    <Card className="text-center p-4">
                        <Sun className="mx-auto mb-2 text-green" size={24} />
                        <div className="text-2xl font-bold">{(stats.avg_solar_kw * 1000).toFixed(0)} W</div>
                        <div className="text-xs text-secondary">Solar Average</div>
                    </Card>
                    <Card className="text-center p-4">
                        <TrendingUp className="mx-auto mb-2 text-red" size={24} />
                        <div className="text-2xl font-bold">{(stats.max_usage_kw * 1000).toFixed(0)} W</div>
                        <div className="text-xs text-secondary">Peak Power</div>
                    </Card>
                    <Card className="text-center p-4">
                        <Thermometer className="mx-auto mb-2 text-orange" size={24} />
                        <div className="text-2xl font-bold">{stats.avg_temperature?.toFixed(0)}°F</div>
                        <div className="text-xs text-secondary">Avg Temperature</div>
                    </Card>
                </div>
            )}

            {/* Hourly Pattern Chart */}
            <Card>
                <div className="mb-4">
                    <h3 className="font-semibold text-lg">24-Hour Usage Pattern</h3>
                    <p className="text-sm text-secondary">
                        Power consumption (blue) and solar generation (green) by hour
                    </p>
                </div>
                <UsageChart data={chartData} />
            </Card>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Device Breakdown */}
                <Card>
                    <h3 className="font-semibold mb-4 text-lg">Device Power Breakdown</h3>
                    <div className="space-y-3">
                        {deviceData.map((device, idx) => (
                            <div key={device.device_name}>
                                <div className="flex justify-between text-sm mb-1">
                                    <span className="font-medium">{device.device_name}</span>
                                    <span className="text-secondary">
                                        {device.percentage_of_total.toFixed(1)}% ({(device.avg_kw * 1000).toFixed(0)} W)
                                    </span>
                                </div>
                                <div className="h-3 w-full bg-surface-secondary rounded-full overflow-hidden">
                                    <div
                                        className="h-full rounded-full transition-all duration-700"
                                        style={{
                                            width: `${Math.min(device.percentage_of_total * 3, 100)}%`,
                                            backgroundColor: deviceColors[idx % deviceColors.length]
                                        }}
                                    />
                                </div>
                            </div>
                        ))}
                    </div>
                </Card>

                {/* Weather Correlation */}
                <Card>
                    <h3 className="font-semibold mb-4 text-lg flex items-center gap-2">
                        <CloudRain size={20} className="text-blue" />
                        Weather Impact on Usage
                    </h3>
                    <div className="space-y-4">
                        {weatherData.map((item, idx) => (
                            <div key={item.temperature_range} className="p-4 rounded-xl bg-background">
                                <div className="flex justify-between items-center mb-2">
                                    <span className="font-medium">{item.temperature_range}</span>
                                    <span className={`text-sm font-semibold ${item.avg_usage_kw > 1 ? 'text-red' :
                                        item.avg_usage_kw > 0.8 ? 'text-orange' : 'text-green'
                                        }`}>
                                        {(item.avg_usage_kw * 1000).toFixed(0)} W avg
                                    </span>
                                </div>
                                <div className="flex gap-4 text-xs text-secondary">
                                    <span>🔥 Heating: {(item.avg_heating_kw * 1000).toFixed(0)} W</span>
                                    <span>📊 {item.readings_count.toLocaleString()} readings</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </Card>
            </div>

            {/* Solar Performance */}
            <Card>
                <h3 className="font-semibold mb-4 text-lg flex items-center gap-2">
                    <Sun size={20} className="text-yellow" />
                    Solar Panel Performance by Hour
                </h3>
                <div className="relative bg-surface-secondary rounded-lg p-4">
                    <div
                        style={{ display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', height: '128px', gap: '2px' }}
                    >
                        {solarData.map((solar) => {
                            const maxSolar = Math.max(...solarData.map(s => s.avg_solar_kw), 0.001);
                            const heightPercent = (solar.avg_solar_kw / maxSolar) * 100;
                            const hasSolar = solar.avg_solar_kw > 0;
                            const barHeight = hasSolar ? Math.max(heightPercent, 5) : 3;
                            return (
                                <div
                                    key={solar.hour}
                                    style={{
                                        flex: 1,
                                        height: `${barHeight}%`,
                                        backgroundColor: hasSolar ? '#FFD60A' : '#3A3A3C',
                                        borderRadius: '4px 4px 0 0',
                                        minWidth: '6px',
                                        cursor: 'pointer',
                                        transition: 'opacity 0.2s'
                                    }}
                                    title={`${solar.hour}:00 - ${(solar.avg_solar_kw * 1000).toFixed(0)} W`}
                                />
                            );
                        })}
                    </div>
                    <div className="flex justify-between text-[10px] text-secondary mt-3">
                        <span>0:00</span>
                        <span>6:00</span>
                        <span>12:00</span>
                        <span>18:00</span>
                        <span>23:00</span>
                    </div>
                </div>
                <p className="text-xs text-secondary mt-3 text-center">
                    Solar generation peaks between 10 AM and 3 PM
                </p>
            </Card>

            {/* Daily Usage Table */}
            {dailyUsage.length > 0 && (
                <Card>
                    <h3 className="font-semibold mb-4 text-lg">Daily Usage Summary</h3>
                    <div className="overflow-x-auto">
                        <table className="w-full text-sm">
                            <thead>
                                <tr className="text-left text-secondary border-b border-surface-secondary">
                                    <th className="pb-2 font-medium">Date</th>
                                    <th className="pb-2 font-medium text-right">Usage (kWh)</th>
                                    <th className="pb-2 font-medium text-right">Solar (kWh)</th>
                                    <th className="pb-2 font-medium text-right">Net (kWh)</th>
                                    <th className="pb-2 font-medium text-right">Temp (°F)</th>
                                </tr>
                            </thead>
                            <tbody>
                                {dailyUsage.slice(0, 7).map((day) => (
                                    <tr key={day.date} className="border-b border-surface-secondary last:border-0">
                                        <td className="py-2">{new Date(day.date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}</td>
                                        <td className="py-2 text-right font-medium">{day.total_usage_kwh.toFixed(1)}</td>
                                        <td className="py-2 text-right text-green">{day.total_solar_kwh.toFixed(1)}</td>
                                        <td className="py-2 text-right">
                                            <span className={day.total_usage_kwh - day.total_solar_kwh > 100 ? 'text-red' : 'text-blue'}>
                                                {(day.total_usage_kwh - day.total_solar_kwh).toFixed(1)}
                                            </span>
                                        </td>
                                        <td className="py-2 text-right text-secondary">{day.avg_temperature?.toFixed(0) || '-'}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </Card>
            )}
        </div>
    );
}
