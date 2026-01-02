'use client';

import { clsx } from 'clsx';
import { motion } from 'framer-motion';

interface SwitchProps {
    checked: boolean;
    onChange: (checked: boolean) => void;
    disabled?: boolean;
}

export default function Switch({ checked, onChange, disabled }: SwitchProps) {
    return (
        <div
            className={clsx(disabled && "opacity-50")}
            style={{
                width: 51,
                height: 31,
                backgroundColor: checked ? 'var(--ios-green)' : 'rgba(120, 120, 128, 0.32)',
                borderRadius: 999,
                position: 'relative',
                cursor: disabled ? 'not-allowed' : 'pointer',
                transition: 'background-color 0.3s'
            }}
            onClick={() => !disabled && onChange(!checked)}
        >
            <motion.div
                layout
                transition={{
                    type: "spring",
                    stiffness: 700,
                    damping: 30
                }}
                style={{
                    width: 27,
                    height: 27,
                    backgroundColor: '#fff',
                    borderRadius: '50%',
                    position: 'absolute',
                    top: 2,
                    left: checked ? 22 : 2,
                    boxShadow: '0 3px 8px rgba(0,0,0,0.15), 0 3px 1px rgba(0,0,0,0.06)'
                }}
            />
        </div>
    );
}
