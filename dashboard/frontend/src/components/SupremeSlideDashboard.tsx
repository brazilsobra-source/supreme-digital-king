import React, { useEffect, useMemo, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Sphere } from '@react-three/drei';

import { useAppStore } from '../store/appStore';
import { useWebSocket } from '../hooks/useWebSocket';
import TemporalEcho from '../screens/TemporalEcho';
import BackgroundScene from './BackgroundScene';
import VoiceCommander from './VoiceCommander';
import GestureController from './GestureController';


import NovaSense from '../screens/NovaSense';
import DivineForge from '../screens/DivineForge';
import Screen5 from '../screens/Screen5';


type ScreenDef = { name: string; icon: string };


const SCREENS: ScreenDef[] = [
    { name: 'Ethereal Throne', icon: '☣️' },
    { name: 'Divine Origin', icon: '🏭' },
    { name: 'Nova Sense', icon: '♻️' },
    { name: 'Temporal Echo', icon: '🔮' },
    { name: 'Omni Essence', icon: '📖' },
];

function ThreeGlobe() {
    return (
        <Canvas camera={{ position: [0, 0, 2.3], fov: 45 }} style={{ height: 200 }}>
            <ambientLight intensity={0.4} />
            <pointLight position={[10, 10, 10]} intensity={1} color="#FFD700" />
            <pointLight position={[-10, -10, -5]} intensity={0.5} color="#A855F7" />
            <Sphere args={[1, 64, 64]}>
                <meshStandardMaterial
                    color="#0a0030"
                    emissive="#06F7F7"
                    emissiveIntensity={0.3}
                    wireframe
                />
            </Sphere>
            <OrbitControls enableZoom={false} enablePan={false} autoRotate autoRotateSpeed={0.6} />
        </Canvas>
    );
}




function EtherealThrone({ bioHeart, bioStress }: { bioHeart: number; bioStress: number }) {
    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-3 h-full overflow-y-auto p-2">

            <div className="flex flex-col gap-3">
                <div className="glass-panel p-3">
                    <h3 className="text-sm font-bold text-violet-400">🧬 ROBOT BODY (HOLO)</h3>
                    <div className="grid grid-cols-2 gap-2 mt-2 text-xs">
                        <div>
                            Neural Pro: <span className="text-cyan-400">Alpha</span>
                        </div>
                        <div>
                            Heart: <span className="text-carmine-400">{bioHeart} bpm</span>
                        </div>
                        <div>
                            Stress: <span className="text-cyan-400">{bioStress}%</span>
                        </div>
                        <div>
                            Shield: <span className="text-gold-400">∞</span>
                        </div>
                    </div>
                </div>

                <div className="glass-panel p-3">
                    <h3 className="text-sm font-bold text-cyan-400">⚡ ENERGY FIELD</h3>
                    <div className="text-xs mt-1">Flow: ∞ | Crystal Dynamics: 72.8</div>
                </div>

                <div className="glass-panel p-3 flex-1">
                    <ThreeGlobe />
                </div>
            </div>

            <div className="flex flex-col gap-3 col-span-1 lg:col-span-2">
                <div className="glass-panel p-3">
                    <h3 className="text-sm font-bold text-purple-400">🔮 GENESIS SUPER BRAIN (QUANTUM CORE)</h3>
                    <div className="flex gap-4 mt-2 text-xs">
                        <span>⚛️ Plasma Spin: ∞ RPM</span>
                        <span>Flux: 100%</span>
                        <span>Neural Sync: 99.99%</span>
                    </div>
                </div>

                <div className="grid grid-cols-3 gap-3">
                    <div className="glass-panel p-2 text-xs">
                        <span className="text-cyan-400">📡 Quantum Comms</span>
                        <p>Andromeda: Connected</p>
                        <p>Orion: 0% Threat</p>

                        <div className="mt-2 pt-2 border-t border-purple-400/20">
                            <p className="text-xs text-gold-400">👽 Galactic Internet Bridge</p>
                            <p className="text-xs">
                                Signal:{' '}
                                <span className="text-cyan-400">
                                    {(system as any)?.galactic?.signal ?? 'Carrier detected'}
                                </span>
                            </p>
                            <p className="text-xs">
                                Origin:{' '}
                                {(system as any)?.galactic?.origin ?? 'Andromeda Galaxy'}
                            </p>
                            <button
                                className="mt-1 text-xs bg-purple-500/20 px-2 py-0.5 rounded-full border border-purple-400/30 hover:bg-purple-400/20 transition-colors"
                            >
                                Translate
                            </button>
                        </div>
                    </div>

                    <div className="glass-panel p-2 text-xs">
                        <span className="text-cyan-400">🛰️ Galactic Radar</span>
                        <div className="w-full h-16 bg-black/30 rounded mt-1" />
                    </div>

                    <div className="glass-panel p-2 text-xs">
                        <span className="text-cyan-400">⚡ Digital Power</span>
                        <p>Lab: 60% | Forge: 90%</p>
                        <p>Shield: 100%</p>
                    </div>
                </div>

                <div className="glass-panel p-3 flex-1">
                    <h3 className="text-sm font-bold text-cyan-400">💻 IMPERIAL TERMINAL [GOD-MODE: ROOT]</h3>
                    <div className="bg-black/50 text-green-400 p-2 mt-2 rounded font-mono text-xs h-32 overflow-y-auto">
                        root@supreme:~# whoami
                        <br />
                        root
                        <br />
                        root@supreme:~# systemctl start universe_override
                        <br />
                        ✅ Universal constants altered (Supreme authorization)
                        <br />
                        root@supreme:~# _
                    </div>
                    <div className="flex gap-2 mt-2">
                        <button className="text-xs bg-cyan-500/20 px-3 py-1 rounded-full border border-cyan-400/30">
                            🌀 Wormhole
                        </button>
                        <button className="text-xs bg-carmine-500/20 px-3 py-1 rounded-full border border-carmine-400/30">
                            💀 Big Reboot
                        </button>
                        <button className="text-xs bg-violet-500/20 px-3 py-1 rounded-full border border-violet-400/30">
                            📁 All Files
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default function SupremeSlideDashboard() {
    // Start websocket to keep Screen 1 live.
    useWebSocket();

    const [showGovernance, setShowGovernance] = useState(false);


    const { activeSlide, setSlide, system, bio } = useAppStore();

    const [globeRotation, setGlobeRotation] = useState({ x: 0, y: 0 });
    const [globeZoom, setGlobeZoom] = useState(3.5);

    const [touchStartX, setTouchStartX] = useState(0);

    const lastKeyTsRef = useRef(0);

    const screen = activeSlide % SCREENS.length;

    const bioHeart = useMemo(() => {
        const v = Number(bio.heart);
        return Number.isFinite(v) ? Math.round(v) : 72;
    }, [bio.heart]);

    const bioStress = useMemo(() => {
        const v = Number(bio.stress);
        return Number.isFinite(v) ? Math.round(v) : 3;
    }, [bio.stress]);

    const next = () => setSlide((screen + 1) % SCREENS.length);
    const prev = () => setSlide((screen - 1 + SCREENS.length) % SCREENS.length);


    const handleTouchStart = (e: React.TouchEvent) => {
        setTouchStartX(e.touches[0].clientX);
    };

    const handleTouchEnd = (e: React.TouchEvent) => {
        const diff = e.changedTouches[0].clientX - touchStartX;
        if (diff > 50) prev();
        else if (diff < -50) next();
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        const now = Date.now();
        if (now - lastKeyTsRef.current < 120) return;
        if (e.key === 'ArrowRight') {
            lastKeyTsRef.current = now;
            next();
        } else if (e.key === 'ArrowLeft') {
            lastKeyTsRef.current = now;
            prev();
        }
    };

    useEffect(() => {
        // allow focus/keyboard on mount
    }, []);


    return (
        <div
            className="h-screen w-screen overflow-hidden flex flex-col bg-transparent"
            onTouchStart={handleTouchStart}
            onTouchEnd={handleTouchEnd}
            onKeyDown={handleKeyDown}
            tabIndex={0}
            autoFocus
        >
            <BackgroundScene rotation={globeRotation} zoom={globeZoom} />


            <header className="flex items-center justify-between px-4 py-2 border-b border-cyan-500/20 z-10 relative">
                <h1 className="text-lg font-bold text-gold-400 glow-text">👑 SUPREME DIGITAL KING</h1>
                <div className="flex gap-3 text-xs items-center">
                    <span className="text-cyan-400">🌍 Earth: Secured</span>
                    <span className="text-purple-400">⚡ Quantum: Delta</span>
                    <span className="text-gold-400">🕒 Time: 1.0x</span>
                    <button
                      onClick={() => setShowGovernance(!showGovernance)}
                      className="text-xs bg-gold-500/20 px-3 py-1 rounded-full border border-gold-400/30 hover:bg-gold-400/20 transition-colors"
                    >
                      🏛️ Governance
                    </button>
                </div>
            </header>

            <main className="flex-1 relative overflow-hidden">
                {showGovernance && (
                    <div
                        className="fixed inset-0 bg-black/70 z-50 flex items-center justify-center"
                        onClick={() => setShowGovernance(false)}
                    >
                        <div
                            className="glass-panel p-4 max-w-md w-full mx-4"
                            onClick={(e) => e.stopPropagation()}
                        >
                            <h3 className="text-lg font-bold text-gold-400">
                              🏛️ DIGITAL GOVERNANCE PROTOCOL
                            </h3>
                            <div className="text-xs mt-3 space-y-2">
                                <p>
                                    Supreme Digital King: <span className="text-cyan-400">BEB</span>
                                </p>
                                <p>Decree #1: All systems autonomous</p>
                                <p>Decree #2: Energy is free (Dark Matter)</p>
                                <p>Decree #3: Knowledge is infinite</p>
                                <p className="text-gold-400">Currency: 1 SUPREME = ∞</p>
                            </div>
                            <button
                                onClick={() => setShowGovernance(false)}
                                className="mt-4 text-xs bg-cyan-500/20 px-3 py-1 rounded-full border border-cyan-400/30"
                            >
                                Close
                            </button>
                        </div>
                    </div>
                )}

                <GestureController
                    onGesture={(type, value) => {
                        if (type === 'rotate') {
                            setGlobeRotation((prev) => ({ ...prev, y: (value ?? 0) * Math.PI }));
                        } else if (type === 'zoom') {
                            setGlobeZoom((prev) =>
                                Math.max(2.5, Math.min(5, prev + (value ?? 0) * 0.1))
                            );
                        } else {
                            setSlide((idx) => (idx + 1) % SCREENS.length);
                        }
                    }}
                />


                <VoiceCommander />

                <AnimatePresence mode="wait">
                    <motion.div
                        key={screen}
                        initial={{ x: 400, opacity: 0, scale: 0.95 }}
                        animate={{ x: 0, opacity: 1, scale: 1 }}
                        exit={{ x: -400, opacity: 0, scale: 0.95 }}
                        transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
                        className="absolute inset-0"
                    >
                        {screen === 0 && <EtherealThrone bioHeart={bioHeart} bioStress={bioStress} />}
                        {screen === 1 && <DivineForge systemData={system} />}
                        {screen === 2 && <NovaSense systemData={system} />}
                        {screen === 3 && <TemporalEcho systemData={system as any} />}
                        {screen === 4 && <Screen5 />}



                        {screen !== 0 && screen !== 1 && screen !== 2 && (
                            <div className="flex items-center justify-center h-full text-4xl text-cyan-600/50">
                                {SCREENS[screen].icon} {SCREENS[screen].name} – Coming in next phase
                            </div>
                        )}

                    </motion.div>
                </AnimatePresence>
            </main>

            <footer className="flex justify-center gap-3 py-3 z-10">
                {SCREENS.map((s, i) => (
                    <button
                        key={i}
                        onClick={() => setSlide(i)}
                        className={`w-3 h-3 rounded-full transition-all duration-300 ${i === screen
                                ? 'bg-cyan-400 shadow-lg shadow-cyan-500/50 scale-125'
                                : 'bg-cyan-700/50 hover:bg-cyan-600'
                            }`}
                        aria-label={`Go to ${s.name}`}
                    />
                ))}
            </footer>
        </div>
    );
}

