import { Canvas } from '@react-three/fiber';
import { OrbitControls, Box, Sphere } from '@react-three/drei';
import { motion } from 'framer-motion';

// ======================
// 3D Matter Replicator (অণু জড়ো হওয়ার অ্যানিমেশন)
// ======================
function ReplicatorCube() {
  return (
    <Canvas camera={{ position: [0, 0, 2.8], fov: 40 }} style={{ height: 160 }}>
      <ambientLight intensity={0.5} />
      <pointLight position={[2, 2, 2]} intensity={1} color="#FFD700" />
      <pointLight position={[-2, -2, -1]} intensity={0.4} color="#06F7F7" />

      {/* Central translucent cube */}
      <Box args={[1, 1, 1]}>
        <meshStandardMaterial color="#A855F7" transparent opacity={0.3} wireframe />
      </Box>

      {/* Particles orbiting inwards */}
      {Array.from({ length: 12 }).map((_, i) => (
        <Sphere
          key={i}
          args={[0.03, 8, 8]}
          position={[
              Math.sin(i * 0.5 + i) * 0.8,
            Math.cos(i * 0.5 + i) * 0.8,
            Math.cos(i + i) * 0.5,
          ]}
        >

          <meshStandardMaterial
            color="#FFD700"
            emissive="#FFD700"
            emissiveIntensity={0.8}
          />
        </Sphere>
      ))}

      <OrbitControls enableZoom={false} enablePan={false} autoRotate autoRotateSpeed={0.4} />
    </Canvas>
  );
}

// ======================
// MAIN DIVINE FORGE COMPONENT
// ======================
type SystemHealth = Record<string, number>;

export default function DivineForge({ systemData }: { systemData?: { health?: SystemHealth } }) {
  const health: SystemHealth = systemData?.health ?? {};


  // For now, backend health units (U01..U43) — placeholder mapping.
  const weaponHealth = health.U46 ?? 92;
  const suitHealth = health.U47 ?? 88;
  const droneHealth = health.U48 ?? 75;
  const graphicsHealth = health.U49 ?? 95;

  void droneHealth;


  const labStatus = (val: number) =>
    val >= 90 ? 'text-green-400' : val >= 70 ? 'text-yellow-400' : 'text-red-400';

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="grid grid-cols-1 lg:grid-cols-3 gap-3 h-full overflow-y-auto p-2"
    >
      {/* LEFT: LABS + LOG */}
      <div className="flex flex-col gap-3 col-span-2">
        <div className="glass-panel p-3">
          <h2 className="text-lg font-bold text-yellow-400 glow-text">🏭 SUPREME CRAFTING FORGE</h2>
          <div className="flex justify-between mt-2 text-xs">
            <span>🔥 Forge Temp: {systemData?.metrics?.forgeTemp ?? '10,000'}°K</span>
            <span>⚙️ Assembly Line: {systemData?.metrics?.assemblyLine ?? '100'}%</span>
            <span>☄️ Meteor Mining: Active</span>
          </div>
        </div>

        {/* 4 Lab Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
          <div className="glass-panel p-2 cursor-pointer hover:border-gold-400/50 transition-colors">
            <h3 className="text-xs font-bold text-gold-400">⚔️ Weapon Lab</h3>
            <div className="text-xs mt-1">
              ETA: 00:20 | Power:{' '}
              <span className={labStatus(weaponHealth)}>{weaponHealth}%</span>
            </div>
            <div className="w-full bg-black/30 h-1 mt-1 rounded">
              <div className="h-full bg-gold-400 rounded" style={{ width: `${weaponHealth}%` }} />
            </div>
          </div>

          <div className="glass-panel p-2 cursor-pointer hover:border-violet-400/50 transition-colors">
            <h3 className="text-xs font-bold text-violet-400">🛡️ Suit Lab</h3>
            <div className="text-xs mt-1">
              ETA: 00:15 | Durability:{' '}
              <span className={labStatus(suitHealth)}>{suitHealth}%</span>
            </div>
            <div className="w-full bg-black/30 h-1 mt-1 rounded">
              <div className="h-full bg-violet-400 rounded" style={{ width: `${suitHealth}%` }} />
            </div>
          </div>

          <div className="glass-panel p-2 cursor-pointer hover:border-cyan-400/50 transition-colors">
            <h3 className="text-xs font-bold text-cyan-400">🤖 Drone Lab</h3>
            <div className="text-xs mt-1">Units: 80/100 | ETA: 01:00</div>
            <div className="w-full bg-black/30 h-1 mt-1 rounded">
              <div className="h-full bg-cyan-400 rounded" style={{ width: '80%' }} />
            </div>
          </div>

          <div className="glass-panel p-2 cursor-pointer hover:border-carmine-400/50 transition-colors">
            <h3 className="text-xs font-bold text-carmine-400">🎨 Graphics Lab</h3>
            <div className="text-xs mt-1">
              Render:{' '}
              <span className={labStatus(graphicsHealth)}>{graphicsHealth}%</span> | 8K/120 FPS
            </div>
            <div className="w-full bg-black/30 h-1 mt-1 rounded">
              <div className="h-full bg-carmine-400 rounded" style={{ width: `${graphicsHealth}%` }} />
            </div>
          </div>
        </div>

        {/* Matter Replicator + Forge Log */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div className="glass-panel p-3">
            <h3 className="text-sm font-bold text-purple-400">⚛️ MATTER REPLICATOR</h3>
            <ReplicatorCube />
            <div className="text-xs mt-2">
              <span className="text-gold-400">Titanium:</span> 99% ready |
              <span className="text-cyan-400"> Graphene:</span> 88% molten
            </div>
          </div>

          <div className="glass-panel p-3">
            <h3 className="text-sm font-bold text-cyan-400">📋 FORGE LOG</h3>
            <div className="text-xs mt-2 space-y-1 overflow-y-auto h-20">
              <p>✅ Weapon Lab: Output ready</p>
              <p>✅ Suit Lab: Durability test passed</p>
              <p>⏳ Drone Lab: Assembly in progress</p>
              <p>✅ Graphics Lab: Render complete</p>
            </div>
          </div>
        </div>
      </div>

      {/* RIGHT: GALACTIC DOCK + NANO-BOTS */}
      <div className="flex flex-col gap-3">
        <div className="glass-panel p-3 mt-3">
          <h3 className="text-sm font-bold text-cyan-400">🛸 INTERSTELLAR DRONE NETWORK</h3>
          <p className="text-xs mt-1">Active Drones: {(systemData as any)?.metrics?.activeDrones ?? '4'} in outer solar system</p>
          <p className="text-xs">Next Relay: <span className="text-gold-400">Mars Orbital Station</span></p>
          <div className="w-full bg-black/30 h-1 mt-1 rounded">
            <div
              className="h-full bg-cyan-400 rounded"
              style={{ width: `${((systemData as any)?.metrics?.droneCoverage ?? 68) as number}%` }}
            />
          </div>
          <p className="text-xs mt-2">
            Coverage: {((systemData as any)?.metrics?.droneCoverage ?? 68) as number}% of heliosphere
          </p>
        </div>

        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-cyan-400">🛸 GALACTIC DOCK</h3>
          <div className="text-xs mt-2 flex items-center gap-2">
            <span className="text-green-400">●</span> Ready for departure
          </div>
        </div>

        <div className="glass-panel p-3">
          <h3 className="text-sm font-bold text-violet-400">☣️ NANO-BOTS</h3>
          <div className="text-xs mt-2 flex items-center gap-2">
            <span className="text-green-400">●</span> Stored (1,024 units)
          </div>
        </div>

        <div className="glass-panel p-3 flex-1">
          <h3 className="text-sm font-bold text-gold-400">⚡ POWER DISTRIBUTION</h3>
          <div className="text-xs mt-2">
            <p>Forge Core: 90%</p>
            <p>Shield Grid: 100%</p>
            <p>Reserve: 75%</p>
          </div>
        </div>
      </div>
    </motion.div>
  );
}


{/* Reality Hack Quick Panel */}
<div className="glass-panel p-3 mt-3">
  <h3 className="text-sm font-bold text-carmine-400">🧪 REALITY HACK</h3>
  <input
    type="range"
    min="8"
    max="12"
    step="0.1"
    defaultValue={systemData?.realityHack?.gravity ?? '9.8'}
    onChange={async (e) => {
      await fetch('/api/command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({ command: `set_gravity ${e.target.value}`, force_run: true }),
      });
    }}
    className="w-full mt-1"
  />
  <p className="text-xs">Gravity: {systemData?.realityHack?.gravity ?? '9.8'} m/s²</p>
</div>
