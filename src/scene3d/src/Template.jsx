// Template scene dasar RIVER-GUARD (React Three Fiber), mengikuti pedoman threejs-skills (CloudAI-X):
// threejs-fundamentals + threejs-react-three-fiber. Salin file ini untuk scene baru; buka lewat template.html.
import { Suspense, useRef } from 'react'
import { createRoot } from 'react-dom/client'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { Model } from './Scene.jsx'   // GLB dari public/models via useGLTF (cache, Draco/meshopt)

// Animasi lewat ref + delta: tanpa setState di useFrame, kecepatan sama di semua refresh rate
function Penanda() {
  const ref = useRef()
  useFrame((_, delta) => { ref.current.rotation.y += delta * 0.5 })
  return (
    <mesh ref={ref} position={[3, 0.5, 0]} castShadow>
      <boxGeometry args={[1, 1, 1]} />
      <meshStandardMaterial color="#d9822b" />
    </mesh>
  )
}

export default function Template() {
  return (
    // shadows="percentage": PCFShadowMap tanpa peringatan deprecation (boolean = PCFSoftShadowMap, r182+)
    // dpr [1, 2]: batasi fill rate di layar high-DPI; tone mapping ACES dan output sRGB = bawaan fiber
    <Canvas shadows="percentage" dpr={[1, 2]} camera={{ position: [6, 5, 8], fov: 45 }}>
      <color attach="background" args={['#eef1f4']} />
      <ambientLight intensity={0.5} />
      <directionalLight position={[5, 8, 4]} intensity={1.5} castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.0005} />
      <mesh rotation-x={-Math.PI / 2} receiveShadow>
        <planeGeometry args={[20, 20]} />
        <meshStandardMaterial color="#c9ced4" />
      </mesh>
      {/* aset yang dimuat hook suspend: batas Suspense di atasnya */}
      <Suspense fallback={null}>
        <Model name="tangki" scale={0.35} />
      </Suspense>
      <Penanda />
      <OrbitControls makeDefault target={[0, 1, 0]} maxPolarAngle={Math.PI / 2} />
    </Canvas>
  )
}

const root = document.getElementById('root')
if (root) createRoot(root).render(<Template />)
