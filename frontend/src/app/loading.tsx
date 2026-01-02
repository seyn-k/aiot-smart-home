import { Bot } from 'lucide-react';

export default function Loading() {
    return (
        <div className="flex flex-col items-center justify-center min-h-screen bg-[var(--ios-background)]">
            <div className="relative">
                <div className="w-20 h-20 rounded-2xl bg-gradient-to-tr from-blue to-teal flex items-center justify-center text-white shadow-xl animate-pulse">
                    <Bot size={40} />
                </div>
                <div className="absolute -inset-4 border-2 border-blue/20 rounded-[24px] animate-[spin_3s_linear_infinite]" />
            </div>
            <h2 className="mt-8 text-xl font-semibold text-primary animate-pulse">Loading AIoT...</h2>
        </div>
    );
}
