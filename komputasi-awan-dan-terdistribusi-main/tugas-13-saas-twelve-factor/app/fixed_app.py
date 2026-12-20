"""
Tugas 13 - Versi perbaikan dari bad_app.py (Twelve-Factor App)

Perubahan utama dibanding bad_app.py:
  - Factor II  (Dependencies): `requests` dideklarasikan & dikunci di requirements.txt
  - Factor III (Config)      : kredensial, endpoint, dan path log dibaca dari
                               environment variable, bukan ditulis di kode
  - Kredensial tidak lagi dicetak ke output (password disamarkan)

Cara menjalankan:
    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    export DATABASE_URL=... PAYMENT_API_KEY=... PAYMENT_API_URL=...
    python fixed_app.py
"""

import os
import sys
from urllib.parse import urlsplit

import requests


# --------------------------------------------------------------------------
# Config (Factor III): semua nilai yang berbeda antar-deploy datang dari env
# --------------------------------------------------------------------------
def ambil_env_wajib(nama):
    """Ambil env var yang wajib ada. Gagal cepat dengan pesan jelas kalau kosong."""
    nilai = os.environ.get(nama)
    if not nilai:
        sys.exit(f"[ERROR] Environment variable '{nama}' belum di-set. Lihat .env.example")
    return nilai


def muat_config():
    return {
        "database_url": ambil_env_wajib("DATABASE_URL"),
        "payment_api_key": ambil_env_wajib("PAYMENT_API_KEY"),
        "payment_api_url": ambil_env_wajib("PAYMENT_API_URL"),
        # Opsional: kalau tidak di-set, log dikirim ke stdout
        "log_path": os.environ.get("LOG_PATH"),
    }


def samarkan_url(url):
    """Ubah URL koneksi database menjadi versi tanpa password agar aman ditampilkan."""
    bagian = urlsplit(url)
    host = bagian.hostname or "?"
    port = f":{bagian.port}" if bagian.port else ""
    user = f"{bagian.username}:***@" if bagian.username else ""
    return f"{bagian.scheme}://{user}{host}{port}{bagian.path}"


# --------------------------------------------------------------------------
# Logika aplikasi
# --------------------------------------------------------------------------
def kirim_notifikasi_pembayaran(config, user_id, jumlah):
    """Kirim notifikasi ke payment gateway eksternal (contoh saja, tidak benar-benar dipanggil)."""
    response = requests.post(
        config["payment_api_url"],
        headers={"Authorization": f"Bearer {config['payment_api_key']}"},
        json={"user_id": user_id, "jumlah": jumlah},
        timeout=10,
    )
    return response.status_code


def catat_log(config, pesan):
    """Tulis log ke file kalau LOG_PATH di-set, kalau tidak ke stdout."""
    if config["log_path"]:
        with open(config["log_path"], "a") as f:
            f.write(pesan + "\n")
    else:
        print(pesan, flush=True)


if __name__ == "__main__":
    config = muat_config()
    print(f"Menghubungkan ke database: {samarkan_url(config['database_url'])}")
    catat_log(config, "Aplikasi dimulai")