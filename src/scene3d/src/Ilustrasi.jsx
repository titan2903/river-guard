import { createContext, useEffect, useMemo, useRef } from 'react'
import {
  Color, DepthTexture, Mesh, MeshBasicMaterial, MeshNormalMaterial, OrthographicCamera, PlaneGeometry, PMREMGenerator, Scene as Adegan,
  ShaderMaterial, Vector2, Vector3, WebGLRenderTarget,
} from 'three'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { useFrame, useThree } from '@react-three/fiber'

// Gaya ilustrasi teknis kanvas utama (rekomendasi-3d §2). Semua komponen di sini hanya dipasang di kanvas utama
// (main.jsx); kamera virtual (Kamera.jsx) dan generator citra (Citra.jsx) punya renderer dan scene sendiri, jadi warna,
// opasitas air, dan pencahayaan yang dibaca Edge AI tidak berubah.

export const TeknisCtx = createContext(false)   // dibaca Scene.jsx: grid lantai hanya di kanvas utama saat gaya teknis

// Lapis 1 = objek presentasi (pulsa aliran, kotak sorot): tampil di render warna, tidak ikut pass normal outline.
export const LAPIS_PRESENTASI = 1

// --- Grid lantai: meshStandardMaterial biasa (tetap menerima bayangan) + garis grid dari posisi dunia, fwidth/smoothstep
export function pasangGrid(warnaGaris) {
  return (shader) => {
    shader.uniforms.uGaris = { value: new Color(warnaGaris) }
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vPosDunia;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvPosDunia = (modelMatrix * vec4(transformed, 1.0)).xyz;')
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vPosDunia;\nuniform vec3 uGaris;\n' +
        'float garis(vec2 p, float lebar) { vec2 g = abs(fract(p - 0.5) - 0.5) / fwidth(p); return 1.0 - smoothstep(0.0, lebar, min(g.x, g.y)); }')
      // grid 5 m tipis + 25 m tebal; memudar di kejauhan agar tidak moiré
      .replace('#include <color_fragment>', '#include <color_fragment>\n' +
        'float jauh = isOrthographic ? 1.0 : 1.0 - smoothstep(120.0, 260.0, length(cameraPosition - vPosDunia));\n' +
        'float gr = max(garis(vPosDunia.xz / 5.0, 1.0) * 0.12, garis(vPosDunia.xz / 25.0, 1.2) * 0.3) * jauh;\n' +
        'diffuseColor.rgb = mix(diffuseColor.rgb, uGaris, gr);')
  }
}

// --- Pencahayaan lingkungan (RoomEnvironment + PMREM): pantulan lembut dan bayangan lebih konsisten
export function Lingkungan({ kuat = 0.18 }) {
  const { gl, scene } = useThree()
  useEffect(() => {
    const pmrem = new PMREMGenerator(gl)
    const ruang = new RoomEnvironment()
    const env = pmrem.fromScene(ruang, 0.04).texture
    ruang.dispose(); pmrem.dispose()   // pedoman threejs-loaders: ruang dan generator tidak dipakai lagi; env tetap
    scene.environment = env
    scene.environmentIntensity = kuat
    return () => { scene.environment = null; env.dispose() }
  }, [gl, scene, kuat])
  return null
}

// --- Outline 2 pass: render warna (MSAA + DepthTexture) lalu render normal (MeshNormalMaterial); garis = tepi kedalaman
// (siluet) atau tepi normal (lipatan). Mengambil alih render (useFrame prioritas 1).
const VERT = /* glsl */ `varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`
const FRAG = /* glsl */ `
#include <common>
uniform sampler2D tWarna; uniform sampler2D tKedalaman; uniform sampler2D tNormal; uniform sampler2D tFokus;
uniform vec3 uSorot; uniform float uAdaFokus;
uniform vec2 uTexel; uniform float uNear; uniform float uFar; uniform float uOrto; uniform vec3 uGaris; uniform float uKuat;
varying vec2 vUv;
float linear(float z) {
  if (uOrto > 0.5) return uNear + z * (uFar - uNear);
  float n = z * 2.0 - 1.0;
  return 2.0 * uNear * uFar / (uFar + uNear - n * (uFar - uNear));
}
void main() {
  vec4 c = texture2D(tWarna, vUv);
  float d0 = linear(texture2D(tKedalaman, vUv).x);
  vec3 n0 = texture2D(tNormal, vUv).xyz * 2.0 - 1.0;
  float tepi = 0.0;
  vec2 o[4]; o[0] = vec2(uTexel.x, 0.0); o[1] = vec2(-uTexel.x, 0.0); o[2] = vec2(0.0, uTexel.y); o[3] = vec2(0.0, -uTexel.y);
  for (int i = 0; i < 4; i++) {
    float d = linear(texture2D(tKedalaman, vUv + o[i]).x);
    tepi = max(tepi, smoothstep(0.03, 0.08, abs(d - d0) / max(d0, 1e-3)));
    vec3 n = texture2D(tNormal, vUv + o[i]).xyz * 2.0 - 1.0;
    tepi = max(tepi, smoothstep(0.2, 0.45, 1.0 - dot(n0, n)));
  }
  vec3 hasil = mix(c.rgb, uGaris, tepi * uKuat);
  // outline fokus: tepi luar topeng komponen yang sedang difokus (lebar ±3 px), juga terlihat di balik objek lain
  if (uAdaFokus > 0.5) {
    float m0 = texture2D(tFokus, vUv).r, m = 0.0;
    for (int i = 1; i <= 3; i++) {
      float s = float(i);
      m = max(m, texture2D(tFokus, vUv + vec2(uTexel.x, 0.0) * s).r); m = max(m, texture2D(tFokus, vUv - vec2(uTexel.x, 0.0) * s).r);
      m = max(m, texture2D(tFokus, vUv + vec2(0.0, uTexel.y) * s).r); m = max(m, texture2D(tFokus, vUv - vec2(0.0, uTexel.y) * s).r);
      m = max(m, texture2D(tFokus, vUv + uTexel * s * 0.7).r); m = max(m, texture2D(tFokus, vUv - uTexel * s * 0.7).r);
    }
    hasil = mix(hasil, uSorot, clamp(m - m0, 0.0, 1.0));
  }
  gl_FragColor = vec4(hasil, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`

// fokus = kunci preset kamera (main.jsx); grup Sorot ber-userData.fokus yang sama diberi outline
export function GarisTepi({ warna, kuat = 0.6, fokus, sorot = '#ffb020' }) {
  const { gl, size } = useThree()
  const dpr = gl.getPixelRatio()
  const t = useMemo(() => {
    const w = Math.max(1, Math.round(size.width * dpr)), h = Math.max(1, Math.round(size.height * dpr))
    // 8-bit, bukan HalfFloat (pedoman threejs-postprocessing): diuji A/B, beda ≈1 tingkat warna, tidak tampak; HalfFloat −5 % FPS
    const warnaRT = new WebGLRenderTarget(w, h, { samples: 4 })
    warnaRT.depthTexture = new DepthTexture(w, h)
    const normalRT = new WebGLRenderTarget(w, h)
    const fokusRT = new WebGLRenderTarget(w, h)   // topeng putih komponen yang difokus
    const mat = new ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, depthTest: false, depthWrite: false,
      uniforms: {
        tWarna: { value: warnaRT.texture }, tKedalaman: { value: warnaRT.depthTexture }, tNormal: { value: normalRT.texture },
        uTexel: { value: new Vector2(1 / w, 1 / h) }, uNear: { value: 0.1 }, uFar: { value: 1000 }, uOrto: { value: 0 },
        uGaris: { value: new Color(warna) }, uKuat: { value: kuat },
        tFokus: { value: fokusRT.texture }, uSorot: { value: new Color(sorot) }, uAdaFokus: { value: 0 },
      },
    })
    const layar = new Adegan()
    layar.add(new Mesh(new PlaneGeometry(2, 2), mat))
    return { warnaRT, normalRT, fokusRT, mat, layar, kamLayar: new OrthographicCamera(-1, 1, 1, -1, 0, 1), normalMat: new MeshNormalMaterial(), putih: new MeshBasicMaterial({ color: 0xffffff }) }
  }, [size.width, size.height, dpr])   // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { t.mat.uniforms.uGaris.value.set(warna); t.mat.uniforms.uKuat.value = kuat }, [t, warna, kuat])
  useEffect(() => { t.mat.uniforms.uSorot.value.set(sorot) }, [t, sorot])
  useEffect(() => () => { t.warnaRT.dispose(); t.normalRT.dispose(); t.fokusRT.dispose(); t.mat.dispose(); t.normalMat.dispose(); t.putih.dispose() }, [t])
  const asli = useRef(new Map())
  const bersih = useRef(new Color())
  useFrame(({ gl: r, scene, camera }) => {
    const u = t.mat.uniforms
    u.uNear.value = camera.near; u.uFar.value = camera.far; u.uOrto.value = camera.isOrthographicCamera ? 1 : 0
    r.setRenderTarget(t.warnaRT)
    r.render(scene, camera)
    // pass normal: tanpa latar, tanpa lapis presentasi, peta bayangan tidak dihitung ulang
    const latar = scene.background, auto = r.shadowMap.autoUpdate, alpha = r.getClearAlpha()
    r.getClearColor(bersih.current)
    scene.background = null; scene.overrideMaterial = t.normalMat; r.shadowMap.autoUpdate = false
    camera.layers.disable(LAPIS_PRESENTASI)
    r.setClearColor(0x8080ff, 1)
    r.setRenderTarget(t.normalRT)
    r.clear()
    r.render(scene, camera)
    camera.layers.enable(LAPIS_PRESENTASI)
    r.setClearColor(bersih.current, alpha)
    scene.background = latar; scene.overrideMaterial = null; r.shadowMap.autoUpdate = auto
    // topeng fokus: hanya mesh di grup terfokus, material putih, tanpa latar (hitam)
    const grup = []
    if (fokus) scene.traverse((o) => { if (o.userData?.fokus === fokus) grup.push(o) })
    u.uAdaFokus.value = grup.length ? 1 : 0
    if (grup.length) {
      const m = asli.current
      for (const g of grup) g.traverse((o) => { if (o.isMesh) { m.set(o, o.material); o.material = t.putih } })
      r.setRenderTarget(t.fokusRT); r.setClearColor(0x000000, 1); r.clear()
      r.shadowMap.autoUpdate = false
      for (const g of grup) r.render(g, camera)
      r.shadowMap.autoUpdate = auto
      for (const [o, mat] of m) o.material = mat
      m.clear()
      r.setClearColor(bersih.current, alpha)
    }
    r.setRenderTarget(null)
    r.render(t.layar, t.kamLayar)
  }, 1)
  return null
}

// --- Proyeksi isometrik: kamera ortografis searah ISO; zoom setara jarak kamera perspektif (tinggi pandang fov 45°)
export const ISO = new Vector3(1, 1.1, 1.25).normalize()
export const TINGGI_PANDANG = 2 * Math.tan((45 / 2) * Math.PI / 180)   // tinggi tampak per meter jarak (fov 45°)
export const zoomUntuk = (jarak, tinggiPx) => tinggiPx / (TINGGI_PANDANG * Math.max(jarak, 1))

export function ProyeksiKamera({ iso, awalTarget }) {
  const { set, get, size } = useThree()
  const kam = useRef(null)
  useEffect(() => {
    const s = get()
    if (!kam.current) {
      kam.current = { persp: s.camera, orto: new OrthographicCamera(-1, 1, 1, -1, 0.1, 3000), arah: new Vector3() }
      kam.current.persp.layers.enable(LAPIS_PRESENTASI)   // pulsa aliran dan kotak sorot ada di lapis 1
      kam.current.orto.layers.enable(LAPIS_PRESENTASI)
    }
    const { persp, orto } = kam.current
    const target = s.controls?.target?.clone() ?? new Vector3(...awalTarget)
    if (iso && s.camera !== orto) {
      const jarak = persp.position.distanceTo(target)
      kam.current.arah.copy(persp.position).sub(target).normalize()
      orto.position.copy(target).addScaledVector(ISO, 600)
      orto.zoom = zoomUntuk(jarak, size.height)
      orto.manual = true
      orto.left = -size.width / 2; orto.right = size.width / 2; orto.top = size.height / 2; orto.bottom = -size.height / 2
      orto.lookAt(target)
      orto.updateProjectionMatrix()
      set({ camera: orto })
    } else if (!iso && s.camera !== persp) {
      const jarak = size.height / (TINGGI_PANDANG * orto.zoom)
      persp.position.copy(target).addScaledVector(kam.current.arah.lengthSq() ? kam.current.arah : ISO, jarak)
      persp.lookAt(target)
      set({ camera: persp })
    }
  }, [iso])   // eslint-disable-line react-hooks/exhaustive-deps
  // frustum ortografis dalam piksel (zoom = piksel per meter); manual = R3F tidak menimpanya
  useEffect(() => {
    const o = kam.current?.orto
    if (!o) return
    o.manual = true
    o.left = -size.width / 2; o.right = size.width / 2; o.top = size.height / 2; o.bottom = -size.height / 2
    o.updateProjectionMatrix()
  }, [size.width, size.height, iso])
  return null
}
