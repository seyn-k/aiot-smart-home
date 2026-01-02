import Navigation from '@/components/layout/Navigation';
import HelperBot from '@/components/HelperBot';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
    return (
        <div className="min-h-screen bg-[var(--ios-background)]">
            <Navigation />
            <main className="md:pl-64 pb-[100px] md:pb-0 min-h-screen transition-all">
                <div className="p-4 md:p-8 max-w-7xl mx-auto page-transition">
                    {children}
                </div>
            </main>
            <HelperBot />
        </div>
    );
}
