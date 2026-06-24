import { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import { Canvas } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

function ThermalBikeModel() {
  return (
    <Canvas camera={{ position: [0, 0.5, 2.5], fov: 45 }} style={{ height: 200 }}>
      <ambientLight intensity={0.3} />
      <pointLight position={[2, 2, 2]} intensity={0.8} color="#FFD700" />
      <pointLight position={[-2, -1, -1]} intensity={0.5} color="#06F7F7" />

      <mesh position={[-0.5, -0.2, 0]}>
        <torusGeometry args={[0.25, 0.06, 16, 32]} />
        <meshStandardMaterial
          color="#A855F7"
          emissive="#A855F7"
          emissiveIntensity={0.5}
          wireframe
        />
      </mesh>
      <mesh position={[0.5, -0.2, 0]}>
        <torusGeometry args={[0.25, 0.06, 16, 32]} />
        <meshStandardMaterial
          color="#A855F7"
          emissive="#A855F7"
          emissiveIntensity={0.5}
          wireframe
        />
      </mesh>
      <mesh position={[0, 0.1, 0]} rotation={[0, 0, Math.PI / 6]}>
        <boxGeometry args={[0.8, 0.15, 0.1]} />
        <meshStandardMaterial
          color="#FFD700"
          emissive="#FFD700"
          emissiveIntensity={0.4}
          wireframe
        />
      </mesh>

      <OrbitControls enableZoom={false} enablePan={false} autoRotate autoRotateSpeed={0.7} />
    </Canvas>
  );
}

type Thermal = {
  heatIndex: number;
  conversion: number;
  thrust: number;
  tempDrop: number;
};

type NovaMetrics = {
  thermal?: Partial<Thermal>;
};

type NovaSenseProps = {
  systemData?: { metrics?: NovaMetrics };
};

export default function NovaSense({ systemData }: NovaSenseProps) {
  const metrics: NovaMetrics = systemData?.metrics ?? {};

  const thermal: Thermal = {
    heatIndex: metrics.thermal?.heatIndex ?? 4200,
    conversion: metrics.thermal?.conversion ?? 99.97,
    thrust: metrics.thermal?.thrust ?? 1200,
    tempDrop: metrics.thermal?.tempDrop ?? 0.001,
  };


  const [leverValue, setLeverValue] = useState(0);

  const chartData = useMemo(() => {
    return {
      labels: ['2026', '2028', '2030', '2032', '2034', '2036'],
      datasets: [
        {
          label: 'Global Temp (°C)',
          data: [
            1.2,
            1.15,
            1.1 - leverValue * 0.5,
            1.0 - leverValue * 0.7,
            0.9 - leverValue,
            0.8 - leverValue * 1.2,
          ],
          borderColor: '#06F7F7',
          backgroundColor: 'rgba(6, 247, 247, 0.1)',
          pointBorderColor: '#FFD700',
          tension: 0.4,
        },
      ],
    };
  }, [leverValue]);

  const chartOptions = useMemo(() => {
    return {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#d0f0ff' } },
      },
      scales: {
        x: {
          ticks: { color: '#d0f0ff' },
          grid: { color: 'rgba(255,255,255,0.05)' },
        },
        y: {
          ticks: { color: '#d0f0ff' },
          grid: { color: 'rgba(255,255,255,0.05)' },
        },
      },
    };
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="grid grid-cols-1 lg:grid-cols-3 gap-3 h-full overflow-y-auto p-2"
    >
      <div className="flex flex-col gap-3 col-span-2">
        <div className="glass-panel p-3">
          <h2 className="text-lg font-bold text-teal-400 glow-text">♻️ EXO-HEAT HARVESTING LAB</h2>
          <div className="flex justify-between mt-2 text-xs">
            <span>🌡️ Heat Index: {thermal.heatIndex} PJ</span>
            <span>🔬 Research: Active</span>
            <span>💚 Earth Cooling: -0.02°C/yr</span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2">
          <div className="glass-panel p-3">
            <h3 className="text-sm font-bold text-cyan-400">🔥 LIVE HEAT CAPTURE</h3>
            <div className="text-xs mt-2 space-y-1">
              <p>Intake: {metrics.thermal?.intake ?? 5000} kW/s</p>
              <p>Conversion: {thermal.conversion}% (Alien Tech)</p>
              <p>Thrust Output: {thermal.thrust} N</p>
              <p>Global Temp Reduction: {thermal.tempDrop}%</p>
              <p className="text-gold-400">Carnot Cycle: Perfect</p>
            </div>
          </div>
          <div className="glass-panel p-3">
            <h3 className="text-sm font-bold text-purple-400">🏍️ PROTOTYPE HEAT BIKE</h3>
            <ThermalBikeModel />
            <div className="text-xs mt-2 space-y-1">
              <p>Battery: 0% | Oil: 0% | Heat Tank: 100%</p>
              <p>Range: ∞ (while Earth is hot)</p>
              <p>Status: Test-1 Passed ✅</p>
            </div>
          </div>
        </div>

        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-gold-400">🕹️ THE MERCY LEVER</h3>
          <p className="text-xs mt-1">
            Pull to cool the Earth. Current impact: {leverValue > 0 ? 'Active' : 'Idle'}
          </p>
          <input
            type="range"
            min="0"
            max="100"
            value={leverValue}
            onChange={(e) => setLeverValue(Number(e.target.value))}
            className="w-full mt-3 accent-gold-400"
          />
          <div className="flex justify-between text-xs mt-1">
            <span>0% (No Cooling)</span>
            <span>{leverValue}% Cooling Applied</span>
            <span>100% (Max Safe)</span>
          </div>
          <div className="mt-4 h-36">
            <Line data={chartData} options={chartOptions} />
          </div>
          <div className="text-center text-xs text-gold-400 mt-2">
            🌍 Estimated lives saved: {Math.floor(leverValue * 100000)} today
          </div>
        </div>
      </div>

      <div className="flex flex-col gap-3">
        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-cyan-400">📡 SATELLITE TRACKING</h3>
          <div className="mt-2 bg-black/30 rounded-lg h-24 flex items-center justify-center text-xs text-cyan-600/50">
            [Mini-Map Placeholder – Integrate N2YO/Leaflet here]
          </div>
          <div className="text-xs mt-2">
            <p>Active Satellites: {systemData?.global?.satellites_active ?? '—'}</p>
            <p>Current Focus: NORAD 25544 (ISS)</p>
          </div>
        </div>
        <div className="glass-panel p-3 flex-1">
          <h3 className="text-sm font-bold text-carmine-400">🌐 GLOBAL THREAT MAP</h3>
          <div className="mt-2 bg-black/30 rounded-lg h-32 flex items-center justify-center text-xs text-carmine-600/50">
            [Threat Heatmap – Integrate with AlienVault OTX / custom API]
          </div>
          <div className="text-xs mt-2 space-y-1">
              <p>Current Threats: 12 active</p>
            <p>
              Security Level: <span className="text-green-400">High</span>
            </p>
          </div>
        </div>
        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-purple-400">🌌 DARK MATTER ENERGY</h3>
          <p className="text-xs mt-1">Harvesting: {systemData?.metrics?.darkMatter ?? '0.02'}% efficiency</p>
          <p className="text-xs">Output: {systemData?.metrics?.darkOutput ?? '1.2'} TW</p>
          <div className="w-full bg-black/30 h-1 mt-1 rounded">
            <div
              className="h-full bg-purple-400 rounded"
              style={{ width: `${systemData?.metrics?.darkMatter ?? 2}%` }}
            />
          </div>
          <p className="text-xs mt-2 text-gold-400">♾️ Infinite clean energy</p>
        </div>

        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-purple-400">⚛️ THERMAL SINGULARITY</h3>
          <p className="text-xs mt-1">Status: Stable</p>
          <p className="text-xs">Cooling Shield: 100%</p>
        </div>
      </div>
    </motion.div>
  );
}


{/* Space Elevator */}
<div className="glass-panel p-3 mt-3">
  <h3 className="text-sm font-bold text-gold-400">🛗 SPACE ELEVATOR</h3>
  <p className="text-xs">Status: <span className="text-green-400">Operational</span></p>
  <p className="text-xs">Cargo: {systemData?.metrics?.elevatorCargo ?? '2,400'} tons</p>
  <p className="text-xs">Next Launch: T-minus 00:45</p>
  <div className="w-full bg-black/30 h-1 mt-1 rounded">
    <div className="h-full bg-gold-400 rounded" style={{ width: `${systemData?.metrics?.elevatorProgress ?? 65}%` }} />
  </div>
</div>
