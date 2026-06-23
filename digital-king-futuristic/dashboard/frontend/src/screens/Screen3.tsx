import { useAppStore } from '../store/appStore';


const Screen3 = () => {
    const nova = useAppStore((state) => state.nova);



    return (
        <div className="w-full h-full p-6 bg-gradient-to-br from-[#02040A] to-[#0B2E1A] overflow-y-auto">
            <h2 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-infinity-cyan to-emerald-400 mb-6">
                ♻️ দ্য নোভা সেন্স
            </h2>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                <div className="bg-white/5 backdrop-blur-lg border border-infinity-cyan/30 rounded-2xl p-6">
                    <h3 className="text-infinity-cyan text-lg">🔥 লাইভ হিট ক্যাপচার</h3>
                    <p className="text-2xl font-mono text-imperial-gold">{nova.heatCapture.intake} kW/s</p>
                    <p className="text-sm text-white/50">দক্ষতা: {nova.heatCapture.efficiency}%</p>
                    <p className="text-sm text-white/50">থ্রাস্ট: {nova.heatCapture.thrust} N</p>
                    <div className="mt-2 w-full bg-white/10 rounded-full h-1.5">
                        <div className="bg-imperial-gold h-1.5 rounded-full" style={{ width: `${nova.heatCapture.efficiency}%` }} />
                    </div>
                </div>

                <div className="bg-white/5 backdrop-blur-lg border border-imperial-gold/30 rounded-2xl p-6 relative overflow-hidden">
                    <h3 className="text-imperial-gold text-lg">🏍️ থার্মাল বাইক</h3>
                    <div className="flex items-center gap-4 mt-2">
                        <div className="w-20 h-20 rounded-full border-2 border-infinity-cyan flex items-center justify-center text-infinity-cyan font-mono">
                            {nova.bike.fuelLevel}%
                        </div>
                        <div>
                            <p className="text-white/80">
                                রেঞ্জ: <span className="text-infinity-cyan">{nova.bike.range}</span>
                            </p>
                            <p className="text-sm text-emerald-400">{nova.bike.status}</p>
                        </div>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-white/5 backdrop-blur-lg border border-white/10 rounded-2xl p-6">
                    <h4 className="text-neon-carmine">🌪️ অ্যাটমোস্ফিয়ারিক থেরাপি</h4>
                    <p className="text-sm text-white/50">ঝড় সক্রিয়: {nova.atmosphere.stormActive ? '✅ হ্যাঁ' : '❌ না'}</p>
                    <p className="text-xs text-white/30">জিও-স্টর্ম জেনারেটর: স্ট্যান্ডবাই</p>
                </div>

                <div className="bg-white/5 backdrop-blur-lg border border-white/10 rounded-2xl p-6">
                    <h4 className="text-neon-violet">📡 এলিয়েন ডিকোডার</h4>
                    <p className="text-sm text-white/70">"{nova.atmosphere.alienSignal}"</p>
                    <p className="text-xs text-white/30">নক্ষত্রদের ভাষা অনুবাদ করা হচ্ছে...</p>
                </div>
            </div>
        </div>
    );
};

export default Screen3;

