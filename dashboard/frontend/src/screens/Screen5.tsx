import { useAppStore } from '../store/appStore';

const Screen5 = () => {
    const omni = useAppStore((state) => state.omni);

    return (
        <div className="w-full h-full flex flex-col items-center justify-start bg-gradient-to-br from-[#02040A] to-[#1B0A15] p-6 overflow-y-auto">
            <div className="w-full max-w-6xl">
                <h2 className="text-3xl md:text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-neon-violet to-imperial-gold mb-6">
                    📖 দ্য ওমনি-এসেন্স
                </h2>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">

                    <div className="bg-white/5 backdrop-blur-lg border border-imperial-gold/30 rounded-2xl p-6 shadow-xl">
                        <h3 className="text-imperial-gold text-lg">📦 পদার্থ লাইব্রেরি</h3>
                        <ul className="mt-3 space-y-2 text-sm text-white/70">
                            <li>🔹 টাইটানিয়াম: <span className="text-white font-semibold">{omni.matter.titanium}%</span></li>
                            <li>🔸 গ্রাফিন: <span className="text-white font-semibold">{omni.matter.graphene}%</span></li>
                            <li>🔻 ডার্ক ফ্লাক্স: <span className="text-infinity-cyan font-semibold">{omni.matter.darkFlux}</span></li>
                        </ul>
                    </div>

                    <div className="bg-white/5 backdrop-blur-lg border border-neon-violet/30 rounded-2xl p-6 shadow-xl">
                        <h3 className="text-neon-violet text-lg">🧬 ডিএনএ লাইব্রেরি</h3>
                        <div className="mt-3 space-y-2 text-sm text-white/70">
                            <div>🧑 মানব: <span className="text-white">{omni.dna.human.join(', ')}</span></div>
                            <div>👽 এলিয়েন: <span className="text-white">{omni.dna.alien.join(', ')}</span></div>
                            <div>🏛️ প্রাচীন: <span className="text-white">{omni.dna.ancient}</span></div>
                        </div>
                    </div>

                    <div className="bg-white/5 backdrop-blur-lg border border-infinity-cyan/30 rounded-2xl p-6 shadow-xl">
                        <h3 className="text-infinity-cyan text-lg">💻 সোর্স-কোড</h3>
                        <div className="mt-3 bg-black/30 border border-white/10 rounded-xl p-4 font-mono text-xs text-white/80">
                            <div>G = <span className="text-imperial-gold">{omni.sourceCode.gravity}</span></div>
                            <div className="mt-1">c = <span className="text-imperial-gold">{omni.sourceCode.lightSpeed}</span></div>
                            <div className="mt-2 text-emerald-400">✅ এডিট: {omni.sourceCode.editable ? 'অনুমোদিত' : 'নিষিদ্ধ'}</div>
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                    <div className="bg-white/5 backdrop-blur-lg border border-imperial-gold/30 rounded-2xl p-6 shadow-xl">
                        <h3 className="text-imperial-gold text-lg">🔗 ইন্টিগ্রেটেড টুলস (Safe Mode)</h3>
                        <div className="mt-3 grid grid-cols-2 gap-2 text-sm text-white/80">
                            <span className="text-green-400">✅ uptime</span>
                            <span className="text-green-400">✅ whoami</span>
                            <span className="text-green-400">✅ ls</span>
                            <span className="text-green-400">✅ pwd</span>
                            <span className="text-green-400">✅ date</span>
                            <span className="text-green-400">✅ hostname</span>
                            <span className="text-green-400">✅ python3 -V</span>
                            <span className="text-green-400">✅ df -h /home</span>
                        </div>
                        <div className="mt-3 text-xs text-white/50">
                            🔒 সেফ-মোড সক্রিয়: শুধু নিরীহ allowlist কমান্ড চলে (UI → WebSocket → Subprocess → RESULT)।
                        </div>
                    </div>

                    <div className="bg-white/5 backdrop-blur-lg border border-imperial-gold/20 rounded-2xl p-6 shadow-xl">
                        <h4 className="text-imperial-gold">🔍 গড-কোয়েরি সার্চ</h4>
                        <div className="mt-3 p-4 bg-black/30 rounded-xl border border-white/10">
                            <div className="text-xs text-white/40">প্রশ্ন:</div>
                            <div className="text-white/90 font-medium">"{omni.godQuery.input}"</div>
                            <div className="text-xs text-white/40 mt-3">উত্তর:</div>
                            <div className="text-infinity-cyan font-mono text-sm mt-1">→ {omni.godQuery.output}</div>
                        </div>
                    </div>

                    <div className="bg-white/5 backdrop-blur-lg border border-neon-carmine/30 rounded-2xl p-6 shadow-xl">
                        <h4 className="text-neon-carmine">🌀 ডাইমেনশনাল পোর্টাল</h4>
                        <div className="mt-3 space-y-2 text-sm text-white/70">
                            <div>স্থানাঙ্ক: <span className="text-white">{omni.portal.coordinates}</span></div>
                            <div>স্ট্যাটাস: <span className="text-emerald-400">{omni.portal.status}</span></div>
                            <div className="pt-3 border-t border-white/10 flex items-center justify-between">
                                <span className="text-white/40">💾 স্টোরেজ</span>
                                <span className="text-infinity-cyan font-mono">{omni.storage.used} / {omni.storage.total}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Screen5;




