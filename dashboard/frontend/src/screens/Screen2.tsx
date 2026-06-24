import { useAppStore } from '../store/appStore';

const Screen2 = () => {
    const forge = useAppStore((state) => state.forge);



    return (
        <div className="w-full h-full p-6 bg-gradient-to-br from-[#0A0E17] to-[#1A0B2E] overflow-y-auto">
            <h2 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-imperial-gold to-neon-violet mb-6">
                🏭 দ্য ক্রিয়েশন ফোর্জ
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
                <div className="bg-white/5 backdrop-blur-lg border border-neon-violet/30 rounded-2xl p-4 shadow-xl">
                    <h3 className="text-lg text-imperial-gold">⚔️ ওয়েপন ল্যাব</h3>
                    <p className="text-sm text-white/50">ইটিএ: {forge.weapon.eta}</p>
                    <div className="w-full bg-white/10 rounded-full h-2 my-2">
                        <div className="bg-imperial-gold h-2 rounded-full" style={{ width: `${forge.weapon.progress}%` }} />
                    </div>
                    <p className="text-xs text-infinity-cyan">
                        {forge.weapon.progress}% · {forge.weapon.type}
                    </p>
                </div>

                <div className="bg-white/5 backdrop-blur-lg border border-neon-violet/30 rounded-2xl p-4 shadow-xl">
                    <h3 className="text-lg text-imperial-gold">🛡️ স্যুট ল্যাব</h3>
                    <p className="text-sm text-white/50">ইটিএ: {forge.suit.eta}</p>
                    <div className="w-full bg-white/10 rounded-full h-2 my-2">
                        <div className="bg-neon-violet h-2 rounded-full" style={{ width: `${forge.suit.progress}%` }} />
                    </div>
                    <p className="text-xs text-infinity-cyan">ইন্টিগ্রিটি: {forge.suit.integrity}%</p>
                </div>

                <div className="bg-white/5 backdrop-blur-lg border border-neon-violet/30 rounded-2xl p-4 shadow-xl">
                    <h3 className="text-lg text-imperial-gold">🤖 ড্রোন ল্যাব</h3>
                    <p className="text-sm text-white/50">ইটিএ: {forge.drone.eta}</p>
                    <div className="w-full bg-white/10 rounded-full h-2 my-2">
                        <div className="bg-infinity-cyan h-2 rounded-full" style={{ width: `${forge.drone.progress}%` }} />
                    </div>
                    <p className="text-xs text-infinity-cyan">ইউনিট: {forge.drone.count}/১০০</p>
                </div>

                <div className="bg-white/5 backdrop-blur-lg border border-neon-violet/30 rounded-2xl p-4 shadow-xl">
                    <h3 className="text-lg text-imperial-gold">🎨 গ্রাফিক্স ল্যাব</h3>
                    <p className="text-sm text-white/50">রেন্ডার: {forge.graphics.renderTime}</p>
                    <div className="w-full bg-white/10 rounded-full h-2 my-2">
                        <div className="bg-neon-carmine h-2 rounded-full" style={{ width: `${forge.graphics.progress}%` }} />
                    </div>
                    <p className="text-xs text-infinity-cyan">{forge.graphics.fps} FPS</p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                <div className="lg:col-span-2 bg-white/5 backdrop-blur-lg border border-white/10 rounded-2xl p-6 h-48 flex items-center justify-center">
                    <span className="text-white/30">🌌 ৩ডি ব্রহ্মাণ্ড ম্যাপ (Three.js বসবে)</span>
                </div>
                <div className="bg-white/5 backdrop-blur-lg border border-white/10 rounded-2xl p-6 h-48 flex flex-col justify-center">
                    <h4 className="text-neon-violet">⚛️ ম্যাটার রেপ্লিকেটর</h4>
                    <p className="text-sm text-white/50">স্ট্যাটাস: {forge.matter.status}</p>
                    <p className="text-xs text-infinity-cyan">
                        টাইটানিয়াম: {forge.matter.titanium}% · গ্রাফিন: {forge.matter.graphene}%
                    </p>
                </div>
            </div>
        </div>
    );
};

export default Screen2;

