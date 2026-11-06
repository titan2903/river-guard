import { Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import { Canvas } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import Scene from './Scene.jsx'
import S11Scene, { TitrasiPanel } from './S11Scene.jsx'
import { useSimState } from './useSimState.js'
import { useTheme } from './theme.js'

const S11 = new URLSearchParams(location.search).get('demo') === 's11'
const VIEW = S11 ? { cam: [0, 6, 10], target: [0, 1, 0] } : { cam: [0, 28, 34], target: [0, 0, 4] }

function App() {
  const { state, source } = useSimState()
  const { theme, mode, next } = useTheme()
  return (
    <>
      <Canvas camera={{ position: VIEW.cam, fov: 45 }} shadows>
        <color attach="background" args={[theme.bg]} />
        <ambientLight intensity={theme.light} />
        <directionalLight position={[20, 30, 10]} intensity={1.2} castShadow shadow-bias={-0.0005} shadow-mapSize={[2048, 2048]} />
        <Suspense fallback={null}>{state && (S11 ? <S11Scene state={state} theme={theme} /> : <Scene state={state} theme={theme} />)}</Suspense>
        <OrbitControls target={VIEW.target} />
      </Canvas>
      <div style={{ position: 'fixed', top: 8, left: 8, color: theme.text, fontSize: 13 }}>
        RIVER-GUARD · sumber: {source} · t = {state?.t ?? '-'} s ·{' '}
        <a href="?" style={{ color: theme.text, fontWeight: S11 ? 400 : 700 }}>Tata letak (S1)</a> ·{' '}
        <a href="?demo=s11" style={{ color: theme.text, fontWeight: S11 ? 700 : 400 }}>Tiga air (S11)</a>
      </div>
      {S11 && state?.s11 && <TitrasiPanel state={state} theme={theme} />}
      <button
        onClick={next}
        aria-label={`Tema: ${mode}. Klik untuk ganti`}
        style={{ position: 'fixed', top: 8, right: 8, padding: '6px 12px', fontSize: 13, cursor: 'pointer', borderRadius: 6,
          border: `1px solid ${theme.wall}`, background: theme.bg, color: theme.text }}
      >
        Tema: {mode}
      </button>
    </>
  )
}

createRoot(document.getElementById('root')).render(<App />)
