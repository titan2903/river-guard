# Deploy ke VPS

Workflow `.github/workflows/deploy-vps.yml` menguji kode (build scene 3D + uji simulator dengan broker), mengirim berkas
ke VPS dengan rsync lewat SSH, lalu menjalankan `scripts/deploy-vps.sh` di VPS (perbarui venv, build scene, mulai ulang
layanan `river-guard`, cek `/api/status`). **Untuk saat ini hanya dijalankan manual**: Actions → *Deploy ke VPS* →
*Run workflow*. Deploy otomatis tiap push ke `main` cukup dengan menambah `push: { branches: [main] }` di bawah `on:`.

## Persiapan VPS (sekali)

Contoh untuk Ubuntu 24.04, pengguna `riverguard`, folder `/opt/river-guard` (sama dengan `deploy/river-guard.service`).

```bash
# paket: Docker (broker + edge), Python 3.12, Node.js 22, rsync, curl
sudo apt install -y docker.io docker-compose-v2 python3-venv rsync curl   # Node 22: dari nodesource atau nvm
sudo useradd -m -s /bin/bash riverguard && sudo usermod -aG docker riverguard
sudo install -d -o riverguard -g riverguard /opt/river-guard

# kunci SSH khusus deploy (buat di komputer lokal, JANGAN pakai kunci pribadi):
#   ssh-keygen -t ed25519 -f river-guard-deploy -N ""
# lalu tempel river-guard-deploy.pub ke /home/riverguard/.ssh/authorized_keys di VPS

# izinkan pengguna deploy HANYA me-restart layanan ini tanpa kata sandi
echo 'riverguard ALL=(root) NOPASSWD: /usr/bin/systemctl restart river-guard' | sudo tee /etc/sudoers.d/river-guard
sudo chmod 440 /etc/sudoers.d/river-guard
```

Jalankan workflow sekali (berkas terkirim, langkah restart akan gagal karena layanan belum ada), lalu pasang layanannya:

```bash
sudo cp /opt/river-guard/deploy/river-guard.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now river-guard
```

Setelah itu setiap *Run workflow* memperbarui dan memulai ulang demo.

## Secret GitHub (Settings → Secrets and variables → Actions)

| Secret | Isi |
| :-- | :-- |
| `VPS_HOST` | alamat IP atau nama host VPS |
| `VPS_USER` | `riverguard` |
| `VPS_PORT` | port SSH (opsional, bawaan 22) |
| `VPS_PATH` | `/opt/river-guard` |
| `VPS_SSH_KEY` | isi kunci privat `river-guard-deploy` |
| `VPS_KNOWN_HOSTS` | keluaran `ssh-keyscan -p <port> <host>`; host key diverifikasi, bukan dimatikan |

Job deploy memakai environment `production`; tambahkan *required reviewers* di Settings → Environments bila deploy
perlu persetujuan.

## Akses dari luar: reverse proxy dengan login

Backend hanya mendengar di `127.0.0.1:8000` dan broker MQTT di `127.0.0.1:1883`. **Jangan** membukanya langsung:
`POST /api/demo` (ganti skenario, jeda) dan `POST /api/kamera` tidak punya autentikasi. Buka lewat nginx + HTTPS +
basic auth; WebSocket (`/ws/`) perlu header upgrade:

```nginx
server {
    server_name river-guard.contoh.id;            # + sertifikat: sudo certbot --nginx
    auth_basic "RIVER-GUARD"; auth_basic_user_file /etc/nginx/river-guard.htpasswd;   # htpasswd -c ...
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

## Yang dikirim dan yang tidak

rsync mengirim isi checkout repo dan menghapus berkas yang sudah dihapus dari repo, kecuali `.venv/`, `node_modules/`,
`src/scene3d/dist/`, `build/`, `data/`, dan `*.sqlite` (log kejadian backend tetap ada antar-deploy). Berkas yang
di-`.gitignore` (mis. `data/`, model `dosis_*.onnx` yang tidak di-commit) tidak ikut terkirim.

Log demo: `journalctl -u river-guard -f` dan `/opt/river-guard/build/demo-log/`.
