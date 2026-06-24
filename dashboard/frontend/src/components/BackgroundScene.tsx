import { useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Ring, Sphere } from '@react-three/drei';
import * as THREE from 'three';

function ParticleField() {
  const mesh = useRef<THREE.Points>(null);
  const count = 600;
  const positions = new Float32Array(count * 3);
  const colors = new Float32Array(count * 3);

  for (let i = 0; i < count; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 8;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 5;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 5;

    const color = new THREE.Color(
      Math.random() > 0.7 ? '#FFD700' : Math.random() > 0.5 ? '#06F7F7' : '#A855F7'
    );

    colors[i * 3] = color.r;
    colors[i * 3 + 1] = color.g;
    colors[i * 3 + 2] = color.b;
  }

  useFrame((_, delta) => {
    if (mesh.current) mesh.current.rotation.y += delta * 0.05;
  });

  return (
    <points ref={mesh}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[positions, 3]} />
        <bufferAttribute attach="attributes-color" args={[colors, 3]} />
      </bufferGeometry>
      <pointsMaterial
        size={0.02}
        vertexColors
        sizeAttenuation
        transparent
        opacity={0.6}
      />
    </points>
  );
}

function EarthGlobe() {
  const texture = new THREE.TextureLoader().load(
    'https://threejs.org/examples/textures/planets/earth_atmos_2048.jpg'
  );

  return (
    <>
      <Sphere args={[1.3, 64, 64]} position={[0, 0, -2]}>
        <meshStandardMaterial
          map={texture}
          emissive="#06F7F7"
          emissiveIntensity={0.15}
        />
      </Sphere>

      <Ring
        args={[1.55, 1.85, 128]}
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, 0, -2]}
      >
        <meshBasicMaterial
          color="#06F7F7"
          side={THREE.DoubleSide}
          transparent
          opacity={0.12}
        />
      </Ring>
    </>
  );
}

interface BackgroundSceneProps {
  rotation?: { x: number; y: number };
  zoom?: number;
}

export default function BackgroundScene({
  rotation = { x: 0, y: 0 },
  zoom = 3.5,
}: BackgroundSceneProps) {
  return (
    <Canvas
      style={{ position: 'fixed', top: 0, left: 0, zIndex: -1 }}

      camera={{ position: [0, 0, zoom], fov: 50 }}
    >
      <ambientLight intensity={0.4} />
      <pointLight position={[2, 2, 2]} intensity={0.8} color="#FFD700" />
      <ParticleField />
      <group rotation={[rotation.x, rotation.y, 0]}>
        <EarthGlobe />
      </group>
    </Canvas>
  );
}

