import React, { Component } from 'react';
import type { ReactNode } from 'react';


interface Props {
    children: ReactNode;
    fallback?: ReactNode;
}

interface State {
    hasError: boolean;
    error?: Error;
}

export default class ErrorBoundary extends Component<Props, State> {
    constructor(props: Props) {
        super(props);
        this.state = { hasError: false };
    }

    static getDerivedStateFromError(error: Error) {
        return { hasError: true, error };
    }

    componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
        console.error('🚨 ড্যাশবোর্ড ক্র্যাশ লগ:', error, errorInfo);
    }

    render() {
        if (this.state.hasError) {
            return this.props.fallback || (
                <div className="flex items-center justify-center h-screen bg-[#02040A] text-white">
                    <div className="text-center p-8 border border-[#FF3366]/30 rounded-2xl backdrop-blur-3xl bg-white/5 max-w-md">
                        <h1 className="text-4xl font-bold text-[#FF3366]">⚠️ সিস্টেম ক্র্যাশ</h1>
                        <p className="text-white/60 mt-2">{this.state.error?.message || 'অজানা ত্রুটি'}</p>
                        <button
                            onClick={() => window.location.reload()}
                            className="mt-4 px-6 py-2 bg-[#FFD700] text-black rounded-full font-bold hover:scale-105 transition"
                        >
                            🔄 রিবুট করুন
                        </button>
                    </div>
                </div>
            );
        }

        return this.props.children;
    }
}

