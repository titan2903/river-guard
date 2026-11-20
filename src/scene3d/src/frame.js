// Fungsi murni atas frame state simulator (tanpa React/three), supaya bisa diuji dengan `node --test` (frame.test.js).
export const AIR = '#3a7d6e'   // air jernih kehijauan (tampilan.JERNIH di src/sim); warna sebenarnya dari simulator

// Isi field yang dibaca scene dengan default agar frame tak lengkap tetap dirender tanpa galat (kontrak §5.10).
export function lengkapi(s) {
  const p = s.pompa ?? {}, k = s.kolam ?? {}
  return {
    ...s,
    sensor: s.sensor ?? {},
    saluran: { ...s.saluran, warna: s.saluran?.warna ?? AIR },
    kolam: { ...k, level: k.level ?? 0, warna: k.warna ?? AIR },
    gerbang: { ...s.gerbang, posisi: s.gerbang?.posisi ?? 1 }, // default = tertutup (fail-safe L0)
    pompa: { kapur: !!p.kapur, flokulan: !!p.flokulan, resirkulasi: !!p.resirkulasi, asam: !!p.asam },
    status: { lapisan: '-', keputusan: '-', ...s.status },
  }
}

// KP4 penuh + gerbang tertutup -> pelimpah ke sungai (sama dengan `luap` di Scene.jsx)
export const meluap = (x) => (x.gerbang?.posisi ?? 0) >= 0.5 && (x.kolam?.level ?? 0) >= 0.999
const tutup = (x) => x.gerbang?.target === 'alih' || x.gerbang?.target === 'tahan'
// Peringatan (awal kondisi, false -> true): jenis = kunci tombol "Lompat ke peringatan" (Presentasi.jsx)
const PERINGATAN = {
  tutup: (f, p) => tutup(f) && !tutup(p) && !f.gerbang?.l0,
  alarm: (f, p) => !!f.kolam?.alarm && !p.kolam?.alarm,
  luap: (f, p) => meluap(f) && !meluap(p),
  l0: (f, p) => !!f.gerbang?.l0 && !p.gerbang?.l0,
  l2: (f, p) => !!f.lapis?.L2?.alarm?.length && !p.lapis?.L2?.alarm?.length,
  lab: (f, p) => !!f.kolam?.uji_lab && !f.kolam.uji_lab.hasil && !(p.kolam?.uji_lab && !p.kolam.uji_lab.hasil),
}
// Momen untuk lompat cepat di rekaman: gerbang berganti target, fase kolam KP4 berganti, dan awal tiap peringatan.
export function momenPenting(frames) {
  const out = []
  frames.forEach((f, i) => {
    const p = frames[i - 1]
    if (!p) return
    if (f.gerbang?.target !== p.gerbang?.target) out.push({ i, t: f.t, jenis: 'gerbang', nilai: f.gerbang?.target })
    if (f.kolam?.fase !== p.kolam?.fase) out.push({ i, t: f.t, jenis: 'fase', nilai: f.kolam?.fase })
    for (const [jenis, cek] of Object.entries(PERINGATAN)) if (cek(f, p)) out.push({ i, t: f.t, jenis })
  })
  return out
}
