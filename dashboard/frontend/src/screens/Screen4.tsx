import { motion } from 'framer-motion';
import { useAppStore } from '../store/appStore';

const Screen4 = () => {
    const temporal = useAppStore((state) => state.temporal);

    return (
        <div className="w-full h-full flex flex-col items-center justify-start bg-gradient-to-br from-[#0A0E17] to-[#1A0B2E] p-6 overflow-y-auto">
            <motion.h2
                className="text-3xl md:text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-imperial-gold to-neon-violet mb-6"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5 }}
            >
                ⏳ দ্য টেম্পোরাল একো
            </motion.h2>

            <div className="w-full max-w-6xl grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Timeline */}
                <motion.div
                    className="bg-white/5 backdrop-blur-lg border border-imperial-gold/20 rounded-2xl p-6 shadow-xl"
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.1 }}
                >
                    <h3 className="text-infinity-cyan text-lg mb-3">📈 সময়রেখা</h3>
                    <p className="text-sm text-white/50 mb-4">বর্তমান ব্রাঞ্চ: </p>
                    <div className="flex items-baseline gap-3">
                        <span className="text-5xl font-extrabold text-white font-mono">{(temporal as { currentYear?: string | number }).currentYear ?? '—'}</span>
                        <span className="text-xs text-white/40">year</span>
                    </div>

                    <div className="mt-4 space-y-2">
                        {Array.isArray((temporal as { timeline?: unknown[] }).timeline)
                            ? (temporal as { timeline?: unknown[] }).timeline!.slice(0, 4).map((t: unknown, idx: number) => (
                                <div key={idx} className="flex items-center justify-between border-t border-white/10 pt-2">
                                    <span className="text-white/80 text-sm font-mono">{(t as { year?: string | number }).year ?? '—'}</span>
                                    <span className="text-[11px] text-white/50 truncate ml-2">{(t as { event?: string }).event ?? ''}</span>
                                    <span
                                        className="w-2.5 h-2.5 rounded-full"
                                        style={{ background: (t as { color?: string }).color || '#FFD700' }}
                                    />
                                </div>
                            ))
                            : null}
                    </div>
                </motion.div>

                {/* Paradox */}
                <motion.div
                    className="bg-white/5 backdrop-blur-lg border border-infinity-cyan/30 rounded-2xl p-6 shadow-xl"
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.2 }}
                >
                    <h3 className="text-infinity-cyan text-lg mb-3">🌀 প্যারাডক্স স্ট্যাটাস</h3>
                    <div className="text-white/60 text-sm">পরিবেশ সংকেত</div>
                    <div className="mt-2 text-3xl font-bold text-white">{(temporal as { paradoxStatus?: string }).paradoxStatus ?? '—'}</div>
                    <div className="mt-2 text-sm text-white/50">ব্রাঞ্চ: {(temporal as { timelineBranches?: number }).timelineBranches ?? 0}টি</div>

                    <div className="mt-5 p-4 rounded-xl bg-black/30 border border-white/10">
                        <div className="text-xs text-white/40">WhatIf</div>
                        <div className="mt-1 text-sm text-imperial-gold font-medium">{(temporal as { whatIf?: { result?: string } }).whatIf?.result ?? 'Fallback ready'}</div>
                    </div>
                </motion.div>

                {/* Consciousness */}
                <motion.div
                    className="bg-white/5 backdrop-blur-lg border border-neon-carmine/30 rounded-2xl p-6 shadow-xl lg:col-span-1"
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.3 }}
                >
                    <h3 className="text-neon-carmine text-lg mb-3">🧠 চেতনা ব্যাকআপ</h3>
                    <div className="text-sm text-white/50">অবস্থা</div>
                    <div className="mt-2 text-2xl font-bold text-white">{(temporal as { consciousnessBackup?: string }).consciousnessBackup ?? '—'}</div>
                    <div className="mt-2 text-xs text-white/40">Avatar</div>
                    <div className="mt-1 text-sm text-infinity-cyan font-mono">{(temporal as { consciousness?: { avatarName?: string } }).consciousness?.avatarName ?? 'Omni-Placeholder'}</div>

                    <div className="mt-4 w-full bg-white/10 rounded-full h-2">
                        <div
                            className="bg-neon-violet h-2 rounded-full"
                            style={{ width: `${(temporal as { timeDilation?: number }).timeDilation ? 60 : 30}%` }}
                        />
                    </div>

                    <div className="mt-3 text-xs text-white/40">Tech Discovery</div>
                    <div className="mt-1 text-sm text-imperial-gold">{(temporal as { techDiscovery?: string }).techDiscovery ?? '—'}</div>

                    {/* Neural Singularity Engine */}
                    <div className="glass-panel p-3 mt-4">
                        <h3 className="text-sm font-bold text-carmine-400">🧬 NEURAL SINGULARITY ENGINE</h3>
                        <p className="text-xs mt-1">
                            Status: <span className="text-green-400">Ready</span>
                        </p>
                        <p className="text-xs">Self-designed features: 0 pending</p>
                        <button
                            onClick={async () => {
                                try {
                                    const res = await fetch('/api/command', {
                                        method: 'POST',
                                        headers: { 'Content-Type': 'application/json' },
                                        body: JSON.stringify({ command: 'evo_seed evolve' }),
                                    });
                                    const data = await res.json();
                                    alert('Evolution triggered: ' + (data.output || 'Check terminal'));
                                } catch (e: any) {
                                    alert('Evolution failed: ' + (e?.message || String(e)));
                                }
                            }}
                            className="mt-2 text-xs bg-carmine-500/20 px-3 py-1 rounded-full border border-carmine-400/30 hover:bg-carmine-400/20 transition-colors"
                        >
                            Trigger Evolution
                        </button>
                    </div>
                </motion.div>
            </div>
        </div>
    );
};

export default Screen4;

