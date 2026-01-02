import { clsx } from 'clsx';
import { ReactNode, HTMLAttributes } from 'react';

interface CardProps extends HTMLAttributes<HTMLDivElement> {
    children: ReactNode;
    className?: string;
    padding?: boolean;
}

export default function Card({ children, className, padding = true, style, ...props }: CardProps) {
    return (
        <div
            className={clsx('ios-card', className)}
            style={{ padding: padding ? undefined : '0', ...style }}
            {...props}
        >
            {children}
        </div>
    );
}
