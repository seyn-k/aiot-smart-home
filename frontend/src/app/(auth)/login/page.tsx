'use client';
import { useState } from 'react';
import Card from '@/components/ui/Card';
import Button from '@/components/ui/Button';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { login } from '@/lib/api';

export default function LoginPage() {
    const router = useRouter();
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoading(true);
        setError(null);

        try {
            await login(email, password);
            // Redirect to dashboard
            router.push('/');
        } catch (err: any) {
            setError(err?.message || 'Login failed. Please check your credentials and try again.');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <Card className="glass !bg-surface !bg-opacity-80 text-center space-y-6 !py-8">
            <div>
                <div className="w-16 h-16 bg-blue rounded-2xl mx-auto mb-4 flex items-center justify-center text-white text-2xl font-bold shadow-lg">
                    AI
                </div>
                <h1 className="text-2xl font-bold">Welcome Back</h1>
                <p className="text-secondary">Sign in to control your smart home.</p>
            </div>

            {error && (
                <div className="bg-red-500/10 border border-red-500/30 text-red-500 px-4 py-3 rounded-xl text-sm text-left">
                    {error}
                </div>
            )}

            <form className="space-y-4" onSubmit={handleLogin}>
                <input
                    type="email"
                    required
                    placeholder="Email Address"
                    className="ios-input"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                />
                <input
                    type="password"
                    required
                    placeholder="Password"
                    className="ios-input"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                />

                <div className="flex justify-between items-center text-sm px-1">
                    <label className="flex items-center gap-2 cursor-pointer select-none">
                        <input type="checkbox" className="accent-blue w-4 h-4" />
                        <span className="text-secondary">Remember me</span>
                    </label>
                    <Link href="#" className="text-blue font-medium hover:opacity-80">Forgot password?</Link>
                </div>

                <Button
                    type="submit"
                    fullWidth
                    className="mt-2 text-lg py-3 shadow-lg hover:shadow-xl transition-shadow bg-blue text-white"
                    disabled={isLoading}
                >
                    {isLoading ? 'Signing In...' : 'Sign In'}
                </Button>
            </form>

            <p className="text-sm text-secondary">
                Don't have an account? <Link href="/signup" className="text-blue font-semibold hover:underline">Sign Up</Link>
            </p>
        </Card>
    );
}
