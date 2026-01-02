import { clsx } from 'clsx';
import { ButtonHTMLAttributes } from 'react';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
    fullWidth?: boolean;
}

export default function Button({
    children,
    className,
    variant = 'primary',
    fullWidth = false,
    style,
    ...props
}: ButtonProps) {

    const getVariantStyles = () => {
        switch (variant) {
            case 'primary': return {}; // Standard ios-btn
            case 'secondary': return { backgroundColor: 'rgba(120, 120, 128, 0.16)', color: 'var(--ios-text)' };
            case 'danger': return { backgroundColor: 'var(--ios-red)' };
            case 'ghost': return { backgroundColor: 'transparent', color: 'var(--ios-blue)', boxShadow: 'none' };
            default: return {};
        }
    };

    return (
        <button
            className={clsx('ios-btn', className)}
            style={{
                width: fullWidth ? '100%' : 'auto',
                ...getVariantStyles(),
                ...style
            }}
            {...props}
        >
            {children}
        </button>
    );
}
