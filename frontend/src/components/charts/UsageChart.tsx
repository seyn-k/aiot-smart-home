'use client';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

export default function UsageChart({ data }: { data: any[] }) {
    return (
        <div style={{ height: '300px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <defs>
                        <linearGradient id="colorConsumption" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#007AFF" stopOpacity={0.3} />
                            <stop offset="95%" stopColor="#007AFF" stopOpacity={0} />
                        </linearGradient>
                        <linearGradient id="colorSolar" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#34C759" stopOpacity={0.3} />
                            <stop offset="95%" stopColor="#34C759" stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} opacity={0.1} />
                    <XAxis
                        dataKey="name"
                        axisLine={false}
                        tickLine={false}
                        tick={{ fill: 'var(--ios-text-secondary)', fontSize: 12 }}
                        dy={10}
                    />
                    <YAxis
                        axisLine={false}
                        tickLine={false}
                        tick={{ fill: 'var(--ios-text-secondary)', fontSize: 12 }}
                    />
                    <Tooltip
                        contentStyle={{
                            backgroundColor: 'var(--ios-surface)',
                            borderRadius: '12px',
                            border: 'none',
                            boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
                            color: 'var(--ios-text)'
                        }}
                        itemStyle={{ color: 'var(--ios-text)' }}
                        labelStyle={{ color: 'var(--ios-text-secondary)' }}
                        formatter={(value: number | undefined, name: string | undefined) => [
                            `${(value || 0).toLocaleString()} W`,
                            name === 'consumption' ? 'Power Usage' : 'Solar'
                        ]}
                    />
                    <Area
                        type="monotone"
                        dataKey="consumption"
                        stroke="#007AFF"
                        strokeWidth={2}
                        fillOpacity={1}
                        fill="url(#colorConsumption)"
                        animationDuration={1500}
                        name="consumption"
                    />
                    <Area
                        type="monotone"
                        dataKey="solar"
                        stroke="#34C759"
                        strokeWidth={2}
                        fillOpacity={1}
                        fill="url(#colorSolar)"
                        animationDuration={1500}
                        name="solar"
                    />
                </AreaChart>
            </ResponsiveContainer>
        </div>
    );
}
