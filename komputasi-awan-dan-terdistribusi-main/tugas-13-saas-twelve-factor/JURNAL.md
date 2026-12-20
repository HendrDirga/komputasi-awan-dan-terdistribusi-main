# Jurnal Proses — Tugas 13

## Proses audit
- Pelanggaran yang ditemukan pertama kali vs yang baru ketemu setelah diskusi ulang: Langsung terlihat saat pertama membaca: DATABASE_URL dan PAYMENT_API_KEY yang hardcoded (Factor III), LOG_PATH yang menunjuk ke /Users/developer-a/... (Factor III), dan requests yang diimpor tanpa adanya requirements.txt (Factor II). Ketiganya cocok dengan tiga kategori petunjuk di README tugas.
Baru ketemu setelah dibaca ulang dan didiskusikan:
print(f"Menghubungkan ke database: {DATABASE_URL}") ternyata membocorkan password ke output, jadi masalahnya bukan hanya "ada di kode" tapi juga "tercetak ke log".
URL payment gateway di dalam requests.post(...) ikut hardcoded. Awalnya kami hanya menganggap PAYMENT_API_KEY sebagai masalah, padahal endpoint sandbox vs produksi juga termasuk config.
Factor I ternyata tidak sesederhana "satu file = satu codebase". Pelanggarannya ada pada rahasia yang masuk ke version control, sehingga memperbaiki file saja tidak cukup: kredensial lama tetap ada di riwayat git dan harus di-rotate.
requests.post tanpa timeout; ini bukan pelanggaran tiga faktor tugas ini, jadi dicatat sebagai perbaikan tambahan saja.
Pembagian pembacaan: setiap faktor dicek satu per satu terhadap isi file, bukan sekadar mencari kata "password"/"key".

## Proses perbaikan
- Kendala saat membuat `fixed_app.py`: Menentukan isi requirements.txt: kami menjalankan pip freeze dari virtualenv bersih yang hanya berisi requests, supaya versi yang dikunci benar-benar yang terpasang (termasuk dependency transitif urllib3, idna, certifi, charset-normalizer), bukan versi yang ditebak.
Nilai default untuk config: godaan awalnya memberi default seperti os.environ.get("DATABASE_URL", "postgresql://..."), tetapi itu akan mengembalikan rahasia ke kode. Diputuskan env wajib tidak punya default dan aplikasi berhenti dengan pesan jelas kalau kosong.
LOG_PATH: kalau dibuat wajib, aplikasi gagal di mesin tanpa folder log. Jadi dibuat opsional dengan fallback ke stdout.
Pembuktian: bad_app.py dijalankan di mesin lain dan crash (FileNotFoundError), lalu fixed_app.py dijalankan dengan dan tanpa env var. Semua keluaran disimpan di folder bukti/.
bad_app.py tidak diubah sama sekali (isinya sama persis), sesuai ketentuan tugas.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
