import { create } from 'zustand';

// ================== টাইপ ডিফিনেশন ==================
export interface BioData {
    heart: number;
    stress: number;
    sync: number;
}

export interface SystemData {
    integrity: number;
    vertexUnits: { id: string; health: number; name: string }[];
}

// স্ক্রিন ২ (Forge) এর ডেটা টাইপ
export interface ForgeData {
    weapon: { eta: string; progress: number; type: string };
    suit: { eta: string; progress: number; integrity: number };
    drone: { eta: string; progress: number; count: number };
    graphics: { renderTime: string; progress: number; fps: number };
    matter: { status: string; titanium: number; graphene: number };
}

// স্ক্রিন ৩ (Nova) এর ডেটা টাইপ
export interface NovaData {
    globalTemp: number;
    coolingRate: number;
    heatCapture: { intake: number; efficiency: number; thrust: number };
    bike: { fuelLevel: number; range: string; status: string };
    atmosphere: { stormActive: boolean; alienSignal: string };
}

export interface AppState {
    bio: BioData;
    system: SystemData;
    forge: ForgeData;
    nova: NovaData;
    activeSlide: number;

    // Screen 4 (Temporal Echo)
    temporal: {
        timeline: { year: number; event: string; color: string }[];
        futureTech: string[];
        whatIf: { query: string; result: string };
        timeDilation: number;
        multiverse: { id: number; name: string; status: string }[];
        consciousness: { uploaded: boolean; avatarName: string };
    };

    // Screen 5 (Omni-Essence)
    omni: {
        matter: { titanium: number; graphene: number; darkFlux: number };
        dna: { human: string[]; alien: string[]; ancient: string };
        sourceCode: { gravity: number; lightSpeed: number; editable: boolean };
        godQuery: { input: string; output: string };
        storage: { used: string; total: string };
        portal: { coordinates: string; status: string };
    };

    updateBio: (payload: Partial<BioData>) => void;
    updateSystem: (payload: Partial<SystemData>) => void;
    updateForge: (payload: Partial<ForgeData>) => void;
    updateNova: (payload: Partial<NovaData>) => void;
    updateTemporal: (payload: Partial<AppState['temporal']>) => void;
    updateOmni: (payload: Partial<AppState['omni']>) => void;
    setSlide: (index: number) => void;
}

// ================== ফলব্যাক (Fallback) ডিফল্ট ডেটা ==================
const DEFAULT_BIO: BioData = { heart: 72, stress: 3, sync: 99.4 };


const DEFAULT_SYSTEM: SystemData = {
    integrity: 99.8,
    vertexUnits: Array.from({ length: 42 }, (_, i) => ({
        id: `U${String(i + 1).padStart(2, '0')}`,
        name: `Vertex-${i + 1}`,
        health: Math.floor(Math.random() * 30) + 70, // ৭০-১০০% র্যান্ডম হেলথ
    })),
};

const DEFAULT_FORGE: ForgeData = {
    weapon: { eta: '00:20', progress: 88, type: 'রেলগান' },
    suit: { eta: '00:15', progress: 67, integrity: 99 },
    drone: { eta: '01:00', progress: 45, count: 42 },
    graphics: { renderTime: '৮ মিনিট', progress: 95, fps: 120 },
    matter: { status: 'সক্রিয়', titanium: 92, graphene: 78 },
};

const DEFAULT_NOVA: NovaData = {
    globalTemp: 4200,
    coolingRate: -0.02,
    heatCapture: { intake: 5000, efficiency: 99.97, thrust: 1200 },
    bike: { fuelLevel: 100, range: '∞', status: 'টেস্ট-১ পাস ✅' },
    atmosphere: { stormActive: false, alienSignal: 'সিগন্যাল সনাক্ত' },
};

const DEFAULT_TEMPORAL = {
    timeline: [
        { year: 2026, event: 'সুপ্রিম ডিজিটাল কিং-এর উত্থান', color: '#FFD700' },
        { year: 2030, event: 'থার্মাল বাইক বিশ্বব্যাপী চালু', color: '#06F7F7' },
        { year: 2050, event: 'পৃথিবী ৫°সে ঠান্ডা', color: '#A855F7' },
        { year: 2100, event: 'টাইপ-১ সভ্যতা', color: '#FF3366' },
    ],
    futureTech: ['কোয়ান্টাম কম্পিউটিং', 'নিউরাল লিংক', 'স্পেস এলিভেটর'],
    whatIf: { query: 'যদি তেল শেষ হয়ে যায়?', result: '২০৩০ সালের মধ্যেই বিকল্প আবিষ্কৃত হবে।' },
    timeDilation: 1.0,
    multiverse: [
        { id: 1, name: 'পৃথিবী-আলফা', status: 'স্থিতিশীল' },
        { id: 2, name: 'পৃথিবী-বিটা (ডাইনোসর)', status: 'সক্রিয়' },
    ],
    consciousness: { uploaded: false, avatarName: 'অমর-৭' },
};

const DEFAULT_OMNI = {
    matter: { titanium: 100, graphene: 85, darkFlux: 0.01 },
    dna: {
        human: ['হোমো সেপিয়েন্স', 'নিয়ান্ডারথাল'],
        alien: ['প্রোক্সিমা বি-১', 'সিরিয়াস-এক্স'],
        ancient: 'অজানা সভ্যতার ডিএনএ',
    },
    sourceCode: { gravity: 6.674, lightSpeed: 299792, editable: true },
    godQuery: { input: 'মহাবিশ্বের অর্থ কী?', output: 'আপনি নিজেই সেই অর্থ।' },
    storage: { used: '১২.৪ টেরাবাইট', total: '∞ (অসীম)' },
    portal: { coordinates: '৫.৫° উত্তর, ৪২.০° পূর্ব', status: 'খোলার জন্য প্রস্তুত' },
};

export const useAppStore = create<AppState>((set) => ({
    bio: DEFAULT_BIO,
    system: DEFAULT_SYSTEM,
    forge: DEFAULT_FORGE,
    nova: DEFAULT_NOVA,
    temporal: DEFAULT_TEMPORAL,
    omni: DEFAULT_OMNI,
    activeSlide: 0,


    updateBio: (payload) => set((state) => ({ bio: { ...state.bio, ...payload } })),
    updateSystem: (payload) => set((state) => ({ system: { ...state.system, ...payload } })),
    updateForge: (payload) => set((state) => ({ forge: { ...state.forge, ...payload } })),
    updateNova: (payload) => set((state) => ({ nova: { ...state.nova, ...payload } })),
    updateTemporal: (payload) => set((state) => ({ temporal: { ...state.temporal, ...payload } })),
    updateOmni: (payload) => set((state) => ({ omni: { ...state.omni, ...payload } })),
    setSlide: (index) => set({ activeSlide: index }),
}));


