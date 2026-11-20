// npm test (node --test, tanpa dependensi). Menjaga kontrak lengkapi() dan momen "Lompat ke peringatan" pada rekaman nyata.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import { AIR, lengkapi, meluap, momenPenting } from './frame.js'

const MOCK = new URL('../public/mock/', import.meta.url)
const rekaman = (n) => JSON.parse(readFileSync(new URL(n, MOCK)))

test('frame kosong dirender dengan default fail-safe', () => {
  const s = lengkapi({})
  assert.equal(s.gerbang.posisi, 1)   // tertutup (L0)
  assert.equal(s.saluran.warna, AIR)
  assert.equal(s.kolam.level, 0)
  assert.deepEqual(s.pompa, { kapur: false, flokulan: false, resirkulasi: false, asam: false })
  assert.deepEqual(s.status, { lapisan: '-', keputusan: '-' })
})

test('nilai yang dikirim tidak ditimpa default', () => {
  const s = lengkapi({ gerbang: { posisi: 0, target: 'lepas' }, kolam: { level: 0.4, fase: 'endap' }, status: { lapisan: 'L1' } })
  assert.equal(s.gerbang.posisi, 0)
  assert.equal(s.gerbang.target, 'lepas')
  assert.equal(s.kolam.fase, 'endap')
  assert.equal(s.status.lapisan, 'L1')
})

test('meluap hanya bila KP4 penuh dan gerbang tertutup', () => {
  assert.equal(meluap({ gerbang: { posisi: 1 }, kolam: { level: 1 } }), true)
  assert.equal(meluap({ gerbang: { posisi: 0 }, kolam: { level: 1 } }), false)
  assert.equal(meluap({ gerbang: { posisi: 1 }, kolam: { level: 0.9 } }), false)
})

test('setiap rekaman bisa dilengkapi dan punya momen gerbang', () => {
  for (const n of readdirSync(MOCK).filter((f) => f.endsWith('.json') && f !== 'demo-s11.json')) {
    const { frames } = rekaman(n)
    assert.ok(frames.length > 0, n)
    frames.forEach((f) => lengkapi(f))
    assert.ok(momenPenting(frames).some((m) => m.jenis === 'gerbang'), `${n}: gerbang tidak pernah berganti target`)
  }
})

test('S1: gerbang menutup lalu batch KP4 lolos dan dilepas', () => {
  const m = momenPenting(rekaman('demo-s1.json').frames)
  const tutup = m.findIndex((x) => x.jenis === 'tutup'), lepas = m.findIndex((x) => x.jenis === 'fase' && x.nilai === 'lepas')
  assert.ok(tutup >= 0 && lepas > tutup)
})

test('S7: luapan KP4 terdeteksi', () => {
  assert.ok(momenPenting(rekaman('demo-s7.json').frames).some((x) => x.jenis === 'luap'))
})
