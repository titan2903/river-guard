# Cek sisa lepas palsu Fe/Mn

Perintah: `src/sim/.venv/bin/python scripts/cek_sisa_fe_mn.py` · seed 7 + 101–105 · mode dengan pemicu · k = 0,85 · TSS σ 15 %, lab σ 5 % · 1200 komposisi × 20 ulangan.

- Lepas palsu Fe/Mn total: 425 (harus sama dengan `rq1-fe-mn` mode 1)
- Komposisi gagal Fe/Mn: 36 (Mn 33, Fe saja 3)
- Tanpa pemicu yang menahan: 27 komposisi (12 tanpa pemicu sama sekali, 15 hanya harian), lepas palsu 417; 26 komposisi dengan ≥ 1 lepas
  - pH masuk 6.02–7.99, Mn masuk 8.0–26.4 mg/L, Mn keluar 4.39–19.66 mg/L, tahap: [('kapur_8.5', 'endap', 'verifikasi'), ('kapur_8.5', 'endap', 'verifikasi', 'kapur_8.5', 'endap', 'verifikasi')]
- Berpemicu (menahan) yang tetap gagal: 9 komposisi, lepas palsu 8
- pH/TSS keluar olah: gagal TSS 243/1200, gagal pH 0/1200

Waktu jalan: 11.1 mnt
