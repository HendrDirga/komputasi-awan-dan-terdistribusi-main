# Jurnal Proses — Tugas 12
 
## Platform PaaS dipilih
 
- **Nama platform & alasan:** PythonAnywhere (free tier "Beginner"). Awalnya kami mencoba Render, tetapi saat membuat Web Service muncul permintaan kartu kredit untuk verifikasi. Kami pindah ke PythonAnywhere karena bisa dipakai tanpa kartu kredit dan mendukung aplikasi Flask lewat konfigurasi WSGI.
 
## Kendala saat deploy
 
1. **Render meminta kartu kredit.** Muncul jendela "Add Card" walaupun memilih instance Free. Solusi: pindah ke PythonAnywhere.
2. **"Something went wrong: Unhandled Exception" saat aplikasi pertama kali dibuka.** Error log menunjukkan `SyntaxError: invalid syntax` di `app.py` baris 18, karena ada huruf `a` berlebih setelah docstring. Solusi: menghapus huruf tersebut di GitHub, menjalankan `git pull` di Bash console, lalu Reload web app. Setelah itu aplikasi berjalan.
 
## Link aplikasi aktif
 
- https://hendradirgadwi.pythonanywhere.com
- Health check: https://hendradirgadwi.pythonanywhere.com/health
 
## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
