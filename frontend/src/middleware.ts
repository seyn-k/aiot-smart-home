import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
    // Get the auth token from cookies
    const token = request.cookies.get('auth_token')?.value;

    // Define paths
    const { pathname } = request.nextUrl;
    const isAuthPage = pathname === '/login' || pathname === '/signup';
    const isPublicResource = pathname.includes('.') || pathname.startsWith('/_next');

    // Ignore public resources (images, nextjs files)
    if (isPublicResource) {
        return NextResponse.next();
    }

    // Redirect logic
    if (!token && !isAuthPage) {
        // Not logged in, trying to access protected route -> Redirect to Login
        return NextResponse.redirect(new URL('/login', request.url));
    }

    if (token && isAuthPage) {
        // Logged in, trying to access auth page -> Redirect to Dashboard
        return NextResponse.redirect(new URL('/', request.url));
    }

    return NextResponse.next();
}

export const config = {
    matcher: ['/((?!api|_next/static|_next/image|favicon.ico).*)'],
};
