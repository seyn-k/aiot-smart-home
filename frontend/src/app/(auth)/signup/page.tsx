'use client';
import { useState } from 'react';
import Card from '@/components/ui/Card';
import Button from '@/components/ui/Button';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { signup } from '@/lib/api';

export default function SignupPage() {
    const router = useRouter();
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState({
        fullName: '',
        email: '',
        password: '',
        confirmPassword: ''
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setFormData(prev => ({
            ...prev,
            [e.target.name]: e.target.value
        }));
    };

    const handleSignup = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoading(true);
        setError(null);

        if (formData.password !== formData.confirmPassword) {
            setError("Passwords do not match");
            setIsLoading(false);
            return;
        }

        try {
            await signup({
                email: formData.email,
                password: formData.password,
                full_name: formData.fullName
            });
            // Redirect to login page after successful signup
            router.push('/login');
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Signup failed. Please try again.');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <Card className="glass !bg-surface !bg-opacity-80 text-center space-y-6 !py-8">
            <div>
                <h1 className="text-2xl font-bold">Create Account</h1>
                <p className="text-secondary">Join AIoT Smart Home.</p>
            </div>

            {error && (
                <div className="bg-red-500/10 border border-red-500/30 text-red-500 px-4 py-2 rounded-xl text-sm">
                    {error}
                </div>
            )}

            <form className="space-y-4" onSubmit={handleSignup}>
                <input
                    type="text"
                    name="fullName"
                    required
                    placeholder="Full Name"
                    className="ios-input"
                    value={formData.fullName}
                    onChange={handleChange}
                />
                <input
                    type="email"
                    name="email"
                    required
                    placeholder="Email Address"
                    className="ios-input"
                    value={formData.email}
                    onChange={handleChange}
                />
                <input
                    type="password"
                    name="password"
                    required
                    placeholder="Password"
                    className="ios-input"
                    value={formData.password}
                    onChange={handleChange}
                />
                <input
                    type="password"
                    name="confirmPassword"
                    required
                    placeholder="Confirm Password"
                    className="ios-input"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                />

                <Button
                    type="submit"
                    fullWidth
                    className="mt-4 text-lg py-3 shadow-lg hover:shadow-xl transition-shadow bg-blue text-white"
                    disabled={isLoading}
                >
                    {isLoading ? 'Creating Account...' : 'Sign Up'}
                </Button>
            </form>

            <p className="text-sm text-secondary">
                Already have an account? <Link href="/login" className="text-blue font-semibold hover:underline">Sign In</Link>
            </p>
        </Card>
    );
}
