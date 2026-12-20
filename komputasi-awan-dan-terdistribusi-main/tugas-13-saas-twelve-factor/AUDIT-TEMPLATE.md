# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** [nama kelompok]

## Factor I — Codebase

**Temuan:** [Dari sisi struktur, bad_app.py memang satu file dalam satu repo, jadi prinsip "satu codebase, banyak deploy" tidak dilanggar secara langsung. Masalahnya ada di apa yang masuk ke version control: DATABASE_URL (berisi password) dan PAYMENT_API_KEY (berformat sk_live_..., yaitu kunci produksi) ditulis di dalam kode sehingga ikut ter-commit. Akibatnya, kode yang sama tidak bisa dipakai bersama untuk deploy lain (dev, staging, produksi) tanpa membawa rahasia produksi, dan siapa pun yang punya akses baca repo otomatis punya akses ke database serta payment gateway. Selain itu, LOG_PATH memuat nama developer (developer-a), yang menandakan file ini ditulis untuk satu laptop saja, bukan untuk satu codebase yang dipakai banyak deploy. Di alur kerja kelompok: bad_app.py dan fixed_app.py hidup berdampingan di satu repo dengan satu riwayat commit (bad_app.py sebagai bukti "before"), jadi tidak ada salinan terpisah atau fork yang bisa menyimpang. [sesuaikan dengan cara kerja kelompok kalian: apakah ada yang mengirim file lewat chat/zip atau semua lewat satu repo?]]

**Perbaikan:** [emua rahasia dan nilai yang berbeda per deploy dikeluarkan dari kode (lihat Factor III), sehingga satu codebase bisa dijalankan di deploy mana pun hanya dengan mengganti environment.
File .env dimasukkan ke .gitignore; yang di-commit hanya .env.example berisi nama variabel tanpa nilai asli.
Karena kredensial lama sudah terlanjur ada di riwayat git, kredensial tersebut dianggap bocor: password database dan API key payment harus di-rotate/dicabut. Menghapusnya dari file saja tidak cukup karena commit lama masih menyimpannya.]

## Factor II — Dependencies

**Temuan:** [bad_app.py meng-import requests, tetapi tidak ada requirements.txt (atau file dependency lain) di folder app/. Aplikasi hanya jalan di mesin yang kebetulan sudah punya requests terpasang di sistem. Di server baru, hasilnya ModuleNotFoundError. Kalaupun di-install manual, versinya tidak terkontrol sehingga perilakunya bisa berbeda antar mesin.]

**Perbaikan:** [app/requirements.txt yang kami buat, dengan versi terkunci (hasil pip freeze dari virtualenv bersih, Python 3.12): ![deskripsi gambar](bukti/requirement.png)
Instalasi dilakukan di virtualenv terisolasi (python -m venv venv && pip install -r requirements.txt) sehingga tidak bergantung pada package global sistem. Bukti instalasi ada di bukti/06-install-dari-requirements.txt.]

## Factor III — Config

**Temuan 1:** [Kredensial dan endpoint yang ditulis langsung di kode:

DATABASE_URL = URL PostgreSQL lengkap dengan user admin, password, dan host internal (baris 14)
PAYMENT_API_KEY = API key live payment gateway (baris 15)
URL endpoint payment gateway https://api.paymentgateway.example.com/v1/notify (baris 23), yang juga bakal berbeda antara sandbox dan produksi
Tambahan: blok __main__ mencetak DATABASE_URL utuh, termasuk password, ke output sehingga rahasia ikut masuk ke log/terminal (terlihat di baris pertama bukti/before.png).]
**Perbaikan 1:** [Semuanya dibaca dari environment variable lewat os.environ: 

config = {
    "database_url": os.environ["DATABASE_URL"],
    "payment_api_key": os.environ["PAYMENT_API_KEY"],
    "payment_api_url": os.environ["PAYMENT_API_URL"],
} 

Di fixed_app.py, pembacaannya lewat fungsi ambil_env_wajib() yang langsung berhenti dengan pesan jelas kalau variabelnya belum di-set. URL database yang ditampilkan juga disamarkan menjadi postgresql://admin:***@host/.... Cara menjalankan di PowerShell:

export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/orders"
export PAYMENT_API_KEY="..."
export PAYMENT_API_URL="https://api.paymentgateway.example.com/v1/notify"
python app/fixed_app.py

]

**Temuan 2:** [Path lokal yang di-hardcode: LOG_PATH = "/Users/developer-a/foodgo/logs/app.log" (baris 17). Path ini hanya ada di laptop milik developer-a. Di mesin lain program langsung crash dengan FileNotFoundError.

bad_app.py crash dengan FileNotFoundError karena path /Users/developer-a/... tidak ada di mesin lain.]

**Perbaikan 2:** [Path log diambil dari env LOG_PATH. Jika tidak di-set, log ditulis ke stdout sehingga aplikasi tetap jalan di mesin/container mana pun tanpa perlu folder tertentu:

log_path = os.environ.get("LOG_PATH")  

Bukti: pada bukti/after.png, fixed_app.py dijalankan tanpa LOG_PATH dan tetap berhasil mencetak Aplikasi dimulai ke terminal, tanpa error FileNotFoundError.]

## Ringkasan Perubahan di `fixed_app.py`

[## Ringkasan Perubahan di `fixed_app.py`

| # | Perubahan dibanding `bad_app.py` | Factor |
|---|---|---|
| 1 | Dibuat `requirements.txt` dengan versi terkunci untuk `requests` dan dependency transitifnya | II |
| 2 | `DATABASE_URL` dipindah dari konstanta di kode ke environment variable | III (dan I, rahasia tidak lagi di repo) |
| 3 | `PAYMENT_API_KEY` dipindah ke environment variable | III (dan I) |
| 4 | Endpoint payment gateway dipindah ke env var `PAYMENT_API_URL` | III |
| 5 | `LOG_PATH` dari path laptop developer menjadi env var opsional; jika tidak di-set, log ditulis ke stdout | III |
| 6 | Validasi env var wajib dengan pesan error jelas (fail fast) lewat `ambil_env_wajib()` | III |
| 7 | Password pada URL database disamarkan saat ditampilkan lewat `samarkan_url()` | III / keamanan |
| 8 | Fungsi menerima `config` sebagai argumen (tidak lagi variabel global) dan `requests.post` diberi `timeout=10` | Praktik tambahan |
| 9 | Ditambah `.env.example` dan `.gitignore` yang mengecualikan `.env` | I, III |
| 10 | Kredensial lama wajib di-rotate karena sudah terlanjur ada di riwayat git | I, III |]
