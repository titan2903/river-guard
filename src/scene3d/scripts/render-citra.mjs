// Render citra latih/uji CV dari scene 3D (proposal §4.6–4.7). Tanpa dependensi baru: server Vite + Chrome headless.
//   npm run citra -- <folder berisi sampel.json>        # PNG -> <folder>/img/<id>.png
// sampel.json dibuat oleh: python -m riverguard_sim.dataset_citra (src/sim). Env CHROME = path Chrome/Chromium.
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { createServer } from 'vite'

const dir = path.resolve(process.argv[2] ?? '../../data/citra')
const sampel = path.join(dir, 'sampel.json')
if (!fs.existsSync(sampel)) { console.error(`tidak ada ${sampel}`); process.exit(1) }
const n = JSON.parse(fs.readFileSync(sampel, 'utf8')).length
fs.mkdirSync(path.join(dir, 'img'), { recursive: true })

let selesai, gagal, jumlah = 0
const hasil = new Promise((ok, err) => { selesai = ok; gagal = err })
const body = (req) => new Promise((ok) => { const b = []; req.on('data', (c) => b.push(c)); req.on('end', () => ok(Buffer.concat(b))) })

const citra = {
  name: 'citra',
  configureServer(s) {
    s.middlewares.use('/__citra', async (req, res) => {
      const url = req.url.split('?')[0]
      if (url === '/sampel.json') return res.setHeader('content-type', 'application/json'), res.end(fs.readFileSync(sampel))
      const b = await body(req)
      const m = url.match(/^\/img\/([\w-]+)\.png$/)   // id dari sampel.json; tolak path lain
      if (m) {
        fs.writeFileSync(path.join(dir, 'img', `${m[1]}.png`), b)
        if (++jumlah % 50 === 0) console.log(`${jumlah}/${n}`)
      } else if (url === '/selesai') selesai(Number(b))
      else if (url === '/galat') gagal(new Error(`halaman: ${b}`))
      else res.statusCode = 404
      res.end()
    })
  },
}

const root = path.resolve(import.meta.dirname, '..')
const server = await createServer({ root, plugins: [citra], server: { port: 0, strictPort: false }, logLevel: 'warn' })
await server.listen()
const profil = fs.mkdtempSync(path.join(os.tmpdir(), 'rg-chrome-'))
const chrome = spawn(process.env.CHROME ?? 'google-chrome', [
  '--headless=new', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--force-device-scale-factor=1',
  '--window-size=400,300', '--no-first-run', `--user-data-dir=${profil}`, `${server.resolvedUrls.local[0]}?citra=1`,
], { stdio: 'ignore' })
chrome.on('exit', (c) => gagal(new Error(`Chrome berhenti (kode ${c})`)))
const batas = setTimeout(() => gagal(new Error('timeout')), Math.max(60, n * 2) * 1000)

try {
  const k = await hasil
  console.log(`${k} citra -> ${path.join(dir, 'img')}`)
  if (k !== n) throw new Error(`jumlah citra ${k} != ${n}`)
} catch (e) {
  console.error(e.message)
  process.exitCode = 1
} finally {
  clearTimeout(batas)
  chrome.removeAllListeners('exit')
  if (chrome.exitCode === null) await new Promise((ok) => { chrome.once('exit', ok); chrome.kill() })
  await server.close()
  fs.rmSync(profil, { recursive: true, force: true, maxRetries: 5 })
}
