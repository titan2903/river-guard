# Pertanyaan untuk Mentoring Terakhir (Finalisasi Proposal RIVER-GUARD, air tambang batubara)

Disusun 14 November 2026 dari bagian proposal yang masih terbuka setelah pivot ke tambang batubara. Semua angka dari `docs/hasil-evaluasi.md` (commit 5cb1c25) dan `docs/estimasi-biaya.md` (commit 46dd6f6), dan hanya berlaku di bawah asumsi simulator. Pertanyaan 1–4 menentukan isi teknis proposal final; dahulukan bila waktu terbatas.

Catat jawaban mentor di kolom "Jawaban" supaya bisa langsung dipakai untuk revisi.

---

### 1. Kebijakan pemicu dan lab mana yang sebaiknya direkomendasikan?

**Konteks.** Pada k = 0,85 dengan kebijakan dasar (lab tunggal, hasil dibandingkan langsung dengan baku mutu), lepas palsu 16,46 % (158 dari 960 batch tidak memenuhi, seed 7) dan 16,9 % pada seed uji 101–105, dengan tahan palsu 12,2 % dan 0,76 uji lab per batch. Kebijakan paling ketat (duplo, hasil lab ≤ 0,85 × BM, k TSS 0,7, lab semua parameter) menurunkannya ke 4,96 % (227/4.580), tetapi tahan palsu naik ke 30,0 % dan uji lab menjadi 1,53 per batch. Kebijakan tunggal ≤ 0,9 × BM + k TSS 0,7 + lab semua parameter memberi 5,59 % dengan 0,77 uji lab per batch. Target nol lepas palsu tidak tercapai pada kebijakan mana pun. Populasi batch adalah ASUMSI kami. (RQ1 tabel k, tabel kebijakan lab)

**Yang berubah:** proposal §4.4 (aturan lepas), §6.4, §8; slide 6 dan 8.

**Jawaban:**

---

### 2. Risiko air ber-Mn tinggi tanpa pemicu: diterima, atau Fe/Mn wajib diuji lab setiap batch?

**Konteks.** Dari 425 lepas palsu Fe/Mn (24.000 batch), 417 berasal dari 27 komposisi ber-Mn tinggi (Mn masuk 8,0–26,4 mg/L, pH 6,02–7,99) yang tidak menurunkan pH dan tidak menaikkan konduktivitas cukup tinggi. Pemicu harian hanya menjadwalkan sampel. Menguji Fe + Mn setiap batch berbiaya Rp100.000 per sampel (tarif PNBP), tetapi setiap batch harus ditahan sampai hasil keluar: pada 5.000 m³/hari dengan lab di lokasi 2–4 jam (ASUMSI; perhitungan kapasitas memakai batas atas 4 jam), itu 833,3 m³ per batch. (RQ1 bagian Fe/Mn; RQ2 tabel KP4 sensor online vs lab; `estimasi-biaya.md` §2.1)

**Yang berubah:** §4.4 (pemicu (d)), §4.3 (ukuran KP4), §8, Bab 10 (OPEX lab).

**Jawaban:**

---

### 3. Adakah data lapangan untuk kecepatan endap hidroksida?

**Konteks.** Kecepatan endap Fe(OH)₃ dan endapan Mn (2,0e-5 m/s tanpa flokulan, 3,0e-4 m/s dengan flokulan) adalah ASUMSI. Hasilnya seperti tebing: pada v_s × 1, lolos siklus pertama S1 dan S2 100 %; pada v_s × 0,5, turun ke 0 %, siklus hampir dua kali lebih lama (±14,9 jam), dan 10 dari 20 batch S1 dikembalikan ke KP1. Data pengendapan yang kami pakai [T8] berasal dari air tambang bauksit. (RQ2 tabel sensitivitas v_s hidroksida)

**Yang berubah:** §4.5, §4.7, §6.4, §8; slide 8.

**Jawaban:**

---

### 4. Apakah lab di lokasi tambang dengan hasil 2–4 jam realistis?

**Konteks.** Simulator mengasumsikan lab di lokasi: TSS 2,5–3 jam, Fe/Mn 2–4 jam (ASUMSI; perhitungan kapasitas memakai batas atas 4 jam). Tarif lab yang kami temukan (Labkesmas Palembang) menulis waktu analisis paket air limbah 10 hari kerja. Pada 5.000 m³/hari, menahan aliran sampai hasil lab luar 2 hari butuh 10.000 m³, lima kali KP4 rancangan (2.000 m³). Bila lab di lokasi tidak lazim, desain harus berubah: KP4 jauh lebih besar, atau batch berpemicu dilepas lebih dulu dengan risiko yang dinyatakan. (RQ2 tabel KP4 sensor online vs lab; `estimasi-biaya.md` §2.1)

**Yang berubah:** §4.3, §4.4, §8, Bab 10.

**Jawaban:**

---

### 5. Opsi biaya mana yang dipresentasikan sebagai acuan?

**Konteks.** Satu titik penaatan (5.000 m³/hari, KP4 2.000 m³): opsi A perangkat marketplace ±Rp180,8–238,6 juta; opsi B merek industri ±Rp785,0–875,7 juta. Keduanya harga listing 13 November 2026, belum termasuk pekerjaan sipil, pompa slurry kapur, logger SPARING, dan PPN. Contoh denda hipotetis: satu temuan Fe 10 mg/L dari swapantau Rp157,5 juta (hampir setara batas bawah opsi A); Mn 14 mg/L Rp525 juta. Masa balik modal belum bisa dihitung karena frekuensi kejadian tidak diketahui. (`estimasi-biaya.md` §1, §1b, §3.1)

**Yang berubah:** Bab 10; slide 10–11.

**Jawaban:**

---

### 6. Apakah validasi fisik wajib ada sebelum penilaian akhir?

**Konteks.** Belum ada perangkat, sensor, kamera, atau air tambang nyata. Uji bench (larutan standar TSS, buffer pH, n ≥ 20) belum dilakukan; yang ada baru 20 sampel virtual per parameter. Kamera hanya diuji pada citra render (AUC oranye 0,925); pada rekaman demo live S4 tertangkap kamera (0,01 m³ lolos pada 30×, 0,55 m³ pada 1×, dengan tahan kamera 300 s ASUMSI), endapan pekat yang ditahan di KP4 saat hujan memicu alarm oranye salah, dan di atas muka 2,0 m kamera diabaikan. Biaya proyek yang benar-benar dikeluarkan Rp420.000 (VPS dan LLM). (hasil-evaluasi bagian sampel bernilai diketahui, RQ3 kamera, batasan 17, 19, dan 21; `estimasi-biaya.md` §5)

**Yang berubah:** §6.3, §8, klaim di slide 7–8.

**Jawaban:**

---

### 7. Format dan batas berkas final?

**Konteks.** Proposal ada di Google Docs, Markdown, dan hasil build PDF/DOCX. Perlu kepastian format pengumpulan (link Google Docs, PDF, atau .docx), batas halaman, apakah repositori kode dan demo perlu dilampirkan, dan apakah aturan referensi ≤ 5 tahun juga berlaku untuk Daftar Rujukan proposal (yang masih memuat regulasi berlaku seperti Kepmen LH 113/2003 dan Kepmen ESDM 1827/2018, serta rujukan klasik kimia).

**Yang berubah:** pengemasan berkas akhir; Daftar Rujukan proposal.

**Jawaban:**

---

### 8. Bagian mana yang paling lemah?

**Konteks.** Dari isi proposal setelah pivot, bagian mana yang menurut mentor paling berisiko ditanyakan juri, sehingga perlu diprioritaskan sebelum pengumpulan?

**Yang berubah:** tergantung jawaban.

**Jawaban:**

---

## Yang perlu disiapkan sebelum mentoring

- [ ] Link [Google Docs proposal](https://docs.google.com/document/d/13TE3PRpXCYsryvzmgBz4HCA73MSudMJvYAVXTTrYjy4/edit) dan [Google Slides](https://docs.google.com/presentation/d/1J04YfDwOiKaDXfWwRc-DZYYVjT9OEP1v5hk1LlW6N-M/edit), keduanya sudah memuat versi tambang batubara dan Daftar Isi Google Docs sudah disegarkan.
- [ ] Ringkasan perubahan sejak Checkpoint 2 dalam satu menit: alasan pivot (Kepmen ESDM 1827/2018 Lamp. V huruf g, SPARING pH/TSS/debit, celah Fe/Mn), apa yang dibangun ulang, dan bahwa semua angka lama tidak berlaku.
- [ ] Tabel RQ1 (tabel k dan tabel kebijakan lab) dan tabel sensitivitas v_s hidroksida dari `docs/hasil-evaluasi.md` siap ditunjukkan.
- [ ] `docs/estimasi-biaya.md` terbuka (opsi A, opsi B, contoh denda).
- [ ] Demo siap jalan (`./scripts/demo.sh`) atau mode rekaman (`?mock=demo-s1`), kalau mentor ingin melihat.
