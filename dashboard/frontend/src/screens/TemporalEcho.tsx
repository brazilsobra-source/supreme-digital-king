import React, { useMemo, useState } from 'react';

import { motion } from 'framer-motion';
import { Line } from 'react-chartjs-2';

// ======================
// DIGITAL AQUARIUM
// ======================
function DigitalAquarium({ memories }: { memories: { id: number; name: string; timestamp: string }[] }) {
  return (
    <div className="glass-panel p-3 h-40 overflow-hidden relative">
      <h3 className="text-sm font-bold text-cyan-400 mb-2">🧠 CONSCIOUSNESS UPLOAD BAY</h3>
      <div className="relative w-full h-24 bg-black/40 rounded-lg overflow-hidden">
        {memories.map((mem) => (
          <motion.div
            key={mem.id}
            className="absolute w-3 h-3 bg-cyan-400 rounded-full shadow-lg shadow-cyan-400/50"
            animate={{
              x: [mem.id * 37 % 300, (mem.id * 67) % 300, (mem.id * 97) % 300],
              y: [mem.id * 11 % 80, (mem.id * 23) % 80, (mem.id * 31) % 80],
            }}
            transition={{ duration: 6 + (mem.id % 7), repeat: Infinity, ease: 'easeInOut' }}

            whileHover={{ scale: 2, transition: { duration: 0.2 } }}
            title={`${mem.name}: ${mem.timestamp}`}
          />
        ))}
      </div>
      <p className="text-xs mt-2 text-cyan-600/80">Click a fish to inspect its memory</p>
    </div>
  );
}

// ======================
// WHAT-IF ENGINE
// ======================
function WhatIfEngine() {
  const [selectedSim, setSelectedSim] = useState<'heat' | 'ai' | 'space'>('heat');
  const [result, setResult] = useState('');

  const simOptions: Array<{ key: 'heat' | 'ai' | 'space'; label: string }> = [
    { key: 'heat', label: '🌡️ Capture 50% Heat' },
    { key: 'ai', label: '🤖 AI Uprising' },
    { key: 'space', label: '🚀 Space Colonization' },
  ];

  const runSimulation = (key: 'heat' | 'ai' | 'space') => {
    setSelectedSim(key);
    if (key === 'heat') {
      setResult('✅ Climate crisis averted by 2030. Global temp drops 0.5°C.');
    } else if (key === 'ai') {
      setResult('⚠️ AI achieves sentience, but remains aligned. Type-1 civilization in 50 years.');
    } else if (key === 'space') {
      setResult('🌌 Permanent Mars colony established by 2045. Interstellar travel by 2100.');
    }
  };

  return (
    <div className="glass-panel p-3">
      <h3 className="text-sm font-bold text-purple-400">⚡ "WHAT-IF" ENGINE</h3>
      <div className="flex gap-2 mt-2">
        {simOptions.map((opt) => (
          <button
            key={opt.key}
            onClick={() => runSimulation(opt.key)}
            className={`text-xs px-2 py-1 rounded-full border transition-all ${
              selectedSim === opt.key
                ? 'bg-purple-500/20 border-purple-400 text-purple-200'
                : 'border-purple-400/30 text-purple-400/70 hover:border-purple-400'
            }`}
          >
            {opt.label}
          </button>
        ))}
      </div>
      {result && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-3 p-2 bg-black/30 rounded text-xs text-gold-400"
        >
          {result}
        </motion.div>
      )}
    </div>
  );
}

// ======================
// QUANTUM CIRCUIT SIMULATOR (placeholder)
// ======================
function QuantumSimulator() {
  return (
    <div className="glass-panel p-3">
      <h3 className="text-sm font-bold text-violet-400">⚛️ QUANTUM CIRCUIT SIMULATOR</h3>
      <div className="mt-2 bg-black/30 rounded-lg h-20 flex items-center justify-center text-xs text-violet-600/50">
        [Qiskit.js Circuit – Quantum Gates: H, CNOT, Measure]
      </div>
      <p className="text-xs mt-2">Current circuit: |0⟩ ⊗ |0⟩ → Bell state</p>
    </div>
  );
}

type TemporalEchoProps = {
  systemData?: {
    temporal?: Record<string, unknown>;
  };
};

export default function TemporalEcho(_props: TemporalEchoProps) {
  void _props;
  const [sentMsg, setSentMsg] = useState('');
  const [entangledMsg, setEntangledMsg] = useState('');

  const timelineYears = useMemo(() => [2026, 2030, 2050, 2100] as const, []);


  const [timeFocus, setTimeFocus] = useState<number>(2030);

  const predictions: Record<number, string> = {
    2026: 'AI assistant surpasses human-level conversation.',
    2030: 'Thermal bikes replace 50% of vehicles globally.',
    2050: 'Earth temperature drops 5°C due to heat harvesting.',
    2100: 'Humanity becomes a Type-1 civilization.',
  };

  const chartData = useMemo(() => {
    return {
      labels: timelineYears.map(String),
      datasets: [

        {
          label: 'Tech Index (log scale)',
          data: [1.5, 3.2, 7.8, 12.5],
          borderColor: '#A855F7',
          backgroundColor: 'rgba(168, 85, 247, 0.1)',
          tension: 0.3,
          pointBorderColor: '#FFD700',
        },
      ],
    };
  }, [timelineYears]);

  const chartOptions = useMemo(() => {
    return {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: '#d0f0ff' } } },
      scales: {
        x: { ticks: { color: '#d0f0ff' }, grid: { color: 'rgba(255,255,255,0.05)' } },
        y: { ticks: { color: '#d0f0ff' }, grid: { color: 'rgba(255,255,255,0.05)' } },
      },
    } as const;
  }, []);

  const memories = useMemo(
    () => [
      { id: 1, name: 'First AI dream', timestamp: '2026-01-15' },
      { id: 2, name: 'Quantum leap', timestamp: '2028-07-04' },
      { id: 3, name: 'Mars landing', timestamp: '2035-02-18' },
      { id: 4, name: 'Dyson sphere start', timestamp: '2077-12-01' },
    ],
    [],
  );

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="grid grid-cols-1 lg:grid-cols-3 gap-3 h-full overflow-y-auto p-2"
    >
      {/* LEFT: Timeline + Predictions */}
      <div className="flex flex-col gap-3 col-span-2">
        <div className="glass-panel p-3">
          <h2 className="text-lg font-bold text-violet-400 glow-text">🔮 TEMPORAL PREDICTIVE CONTROLLER</h2>
          <div className="flex justify-between mt-2 text-xs">
            <span>⏳ Time Dilation: +50 Years</span>
            <span>🧬 Predictor: Active</span>
            <span>🌌 Probability: 99.9%</span>
          </div>
        </div>

        {/* Horizontal Timeline */}
        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-cyan-400">📈 TIMELINE VISUALIZER</h3>
          <div className="relative mt-4 flex justify-between items-center">
            {timelineYears.map((year) => (
              <div
                key={year}
                className="flex flex-col items-center cursor-pointer"
                onClick={() => setTimeFocus(year)}
              >
                <div
                  className={`w-3 h-3 rounded-full ${
                    timeFocus === year ? 'bg-gold-400 shadow-lg shadow-gold-500/50' : 'bg-violet-400/50'
                  }`}
                />
                <span className="text-xs mt-1 text-cyan-400">{year}</span>
              </div>
            ))}
            <div className="absolute top-2 left-0 right-0 h-0.5 bg-violet-400/30 -z-10" />
          </div>

          <motion.div
            key={timeFocus}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-3 p-2 bg-black/30 rounded text-xs text-gold-400"
          >
            {predictions[timeFocus]}
          </motion.div>
        </div>

        {/* Chart and What-If */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div className="glass-panel p-3">
            <h3 className="text-sm font-bold text-cyan-400">📊 FUTURE TRENDS</h3>
            <div className="h-36">
              <Line data={chartData as never} options={chartOptions as never} />
            </div>
          </div>
          <WhatIfEngine />
        </div>

        <DigitalAquarium memories={memories} />
      </div>

      {/* RIGHT: Quantum + Meta */}
      <div className="flex flex-col gap-3">
        <QuantumSimulator />

        {/* Quantum Entanglement */}
        <div className="glass-panel p-3 mt-3">
          <h3 className="text-sm font-bold text-purple-400">⚛️ QUANTUM ENTANGLEMENT</h3>
          <p className="text-xs mt-1">Partner Node: <span className="text-cyan-400">BEB-Alpha (Andromeda)</span></p>
          <p className="text-xs">Status: <span className="text-green-400">Entangled</span></p>
          <button
            onClick={() => {
              setSentMsg(`Message sent at ${new Date().toLocaleTimeString()}`);
              setTimeout(() => setEntangledMsg(`Response: "State ${Math.random().toFixed(3)}"`), 200);
            }}
            className="mt-2 text-xs bg-purple-500/20 px-3 py-1 rounded-full border border-purple-400/30 hover:bg-purple-400/20 transition-colors"
          >
            Send Instant Message
          </button>
          {sentMsg && <p className="text-xs text-gold-400 mt-2">{sentMsg}</p>}
          {entangledMsg && <p className="text-xs text-cyan-400 mt-1">{entangledMsg}</p>}
        </div>

        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-cyan-400">🌀 TIME LOOP STATUS</h3>

          {/* Time Crystal Computing */}
          <div className="glass-panel p-3 mt-3">
            <h3 className="text-sm font-bold text-gold-400">🕰️ TIME CRYSTAL COMPUTING</h3>
            <p className="text-xs mt-1">
              State: <span className="text-green-400">Perpetual oscillation</span>
            </p>
            <p className="text-xs">Cycle: {(systemData as any)?.metrics?.timeCrystalCycle ?? '4.2'} ms</p>
            <p className="text-xs">
              Computations per cycle: {(systemData as any)?.metrics?.timeCrystalOps ?? '1.3e12'}
            </p>
            <div className="w-full bg-black/30 h-1 mt-1 rounded">
              <div className="h-full bg-gold-400 rounded" style={{ width: '100%' }} />
            </div>
            <p className="text-xs mt-2 text-gold-400">♾️ Infinite loop stability</p>
          </div>

          <p className="text-xs mt-1">Loop: Closed</p>
          <p className="text-xs">Signal: Incoming from 2077</p>
        </div>
        <div className="glass-panel p-3 flex-1">
          <h3 className="text-sm font-bold text-carmine-400">🤖 FUTURE TECH ARCHIVE</h3>
          <div className="text-xs mt-2 space-y-2">
            <p>2030: Thermal Bikes Global (0% oil)</p>
            <p>2050: Earth Cooled 5°C</p>
            <p>2100: Type-1 Civilization</p>
          </div>
        </div>
      </div>
    </motion.div>
  );
}


{/* AI Civilization Simulator */}
<div className="glass-panel p-3 mt-3">
  <h3 className="text-sm font-bold text-violet-400">🧬 AI CIVILIZATION SIMULATOR</h3>
  <p className="text-xs">Era: {systemData?.sim?.era ?? 'Iron Age'}</p>
  <button
    onClick={async () => {
      await fetch('/api/command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({ command: 'sim_evolve', force_run: true }),
      });
    }}
    className="mt-2 text-xs bg-violet-500/20 px-3 py-1 rounded-full border border-violet-400/30"
  >
    Advance 1000 Years
  </button>
</div>
