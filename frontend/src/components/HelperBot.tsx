'use client';
import { useState, useEffect } from 'react';
import { usePathname } from 'next/navigation';
import { Bot, X, Send, ChevronDown } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function HelperBot() {
    const [isOpen, setIsOpen] = useState(false);
    const [inputText, setInputText] = useState('');
    const pathname = usePathname();

    // Auto-close chat when navigating to a new page
    useEffect(() => {
        setIsOpen(false);
    }, [pathname]);

    // Don't render the bot on the settings page
    if (pathname === '/settings') {
        return null;
    }

    return (
        <>
            <AnimatePresence>
                {isOpen && (
                    <motion.div
                        initial={{ opacity: 0, y: 20, scale: 0.9 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 20, scale: 0.9 }}
                        className="fixed bottom-110px right-4 md:bottom-24 md:right-8 w-full md:w-[400px] max-w-[calc(100vw-32px)] h-[500px] max-h-[60vh] glass bg-surface rounded-2xl shadow-lg z-60 flex flex-col border border-divider overflow-hidden"
                    >
                        {/* Header */}
                        <div className="px-4 py-3 border-b border-divider flex justify-between items-center bg-surface backdrop-blur">
                            <div className="flex items-center gap-3">
                                <div className="w-9 h-9 rounded-full bg-gradient-to-tr from-blue to-teal flex items-center justify-center text-white font-bold text-sm shadow-sm ring-1 ring-white/10">
                                    <Bot size={18} />
                                </div>
                                <div className="flex flex-col">
                                    <h3 className="font-bold text-sm leading-none mb-0.5">Smart Assist</h3>
                                    <p className="text-[11px] text-secondary font-medium leading-none">Online</p>
                                </div>
                            </div>
                            <button onClick={() => setIsOpen(false)} className="p-1.5 hover:bg-white/10 rounded-full transition-colors">
                                <X size={18} className="text-secondary" />
                            </button>
                        </div>

                        {/* Chat Area */}
                        <div className="flex-1 p-4 overflow-y-auto space-y-4 bg-surface-secondary">
                            <div className="flex gap-3 items-start">
                                <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-blue to-teal flex-shrink-0 flex items-center justify-center text-white text-xs shadow-sm mt-0.5 ring-1 ring-white/10">
                                    <Bot size={14} />
                                </div>
                                <div className="bg-surface px-4 py-3 rounded-2xl rounded-tl-none text-sm max-w-[85%] shadow-sm border border-divider leading-relaxed text-primary">
                                    Hello! I'm your AIoT Assistant. I can help you manage your devices or explain your energy usage. How can I help today?
                                </div>
                            </div>
                        </div>

                        {/* Input Area */}
                        <div className="p-3 border-t border-divider bg-surface">
                            <div className="flex gap-2 items-center p-1">
                                <input
                                    type="text"
                                    value={inputText}
                                    onChange={(e) => setInputText(e.target.value)}
                                    placeholder="Ask something..."
                                    className="flex-1 bg-surface-secondary rounded-full px-4 py-2.5 text-sm outline-none transition-all border border-transparent focus:border-blue focus:bg-surface text-white placeholder:text-gray-400"
                                />
                                <button className="w-8 h-8 bg-blue rounded-full flex items-center justify-center text-white shadow-md hover:shadow-lg active:scale-95 transition-all hover:bg-blue-600 shrink-0">
                                    <Send size={14} className="ml-0.5" fill="currentColor" />
                                </button>
                            </div>
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>

            <AnimatePresence>
                {!isOpen && (
                    <motion.button
                        key="fab"
                        initial={{ scale: 0, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        exit={{ scale: 0, opacity: 0 }}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={() => setIsOpen(true)}
                        className="fixed bottom-100px right-4 md:bottom-8 md:right-8 w-16 h-16 bg-transparent flex items-center justify-center z-60"
                    >
                        <div className="w-16 h-16 relative filter drop-shadow-xl">
                            <img
                                src="/robot-assistant.png"
                                alt="AI Helper"
                                className="w-full h-full object-contain"
                            />
                        </div>
                    </motion.button>
                )}
            </AnimatePresence>


        </>
    );
}

