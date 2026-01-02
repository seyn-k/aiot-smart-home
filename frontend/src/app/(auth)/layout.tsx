export default function AuthLayout({ children }: { children: React.ReactNode }) {
    return (
        <div className="min-h-screen bg-[var(--ios-background)] flex flex-col justify-center items-center p-4">
            <div className="w-full max-w-md page-transition">
                {children}
            </div>
        </div>
    );
}
