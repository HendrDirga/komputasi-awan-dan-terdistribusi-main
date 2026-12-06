# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi

- Skenario dipilih & alasan: Kami memilih **backup otomatis terjadwal** untuk data pesanan FoodGo. Alasan utamanya, kehilangan data transaksi adalah risiko terbesar bagi sebuah layanan pesan-antar, dan backup rutin adalah cara termurah untuk menguranginya. Tool yang dipakai juga sederhana dan sudah lazim di Linux (`cron` untuk penjadwalan dan `rsync` untuk menyalin), jadi tidak perlu menambah aplikasi lain. Dibandingkan dua skenario lain, hasil backup paling gampang dibuktikan karena setiap eksekusi menghasilkan folder snapshot baru. Untuk keperluan demonstrasi, jadwalnya kami set setiap menit (di lingkungan nyata cukup sehari sekali), dan jumlah snapshot dibatasi 5 terbaru agar penyimpanan tidak terus membengkak.

## Kendala saat build/run

- **WSL 2 rusak, Docker Desktop tidak bisa menyala.** Docker Desktop menampilkan pesan "WSL is unresponsive", dan perintah `wsl --shutdown` mengeluarkan error `REGDB_E_CLASSNOTREG` yang menandakan instalasi WSL korup. Kami menjalankan fitur perbaikan otomatis WSL lewat PowerShell Administrator hingga `wsl --version` menampilkan informasi versi dengan normal, lalu Docker Desktop dijalankan ulang.
- **Line ending CRLF bawaan Windows.** File yang disimpan di Windows memakai CRLF, sementara script Bash di Linux mengharapkan LF, sehingga `provision.sh` bisa gagal dieksekusi di dalam container. Solusinya, `provision.sh` dan `Dockerfile` diubah ke LF di VS Code sebelum proses build.
- **Container tidak memiliki systemd.** Pada VM biasa, daemon cron aktif sendiri saat booting, tetapi di container hal itu tidak terjadi sehingga mendaftarkan jadwal lewat `crontab` saja belum cukup. Kami memanggil `cron` secara langsung dari `provision.sh` dan memastikan prosesnya hidup dengan `pgrep`.
- **Retensi justru membuang snapshot yang terbaru.** Setelah lebih dari lima menit, `ls /data/backup` hanya memperlihatkan 5 snapshot paling lama. Penyebabnya, `rsync -a` ikut menyalin waktu modifikasi folder sumber sehingga semua snapshot terlihat berumur sama, lalu `ls -t` mengurutkannya menurut nama secara menaik dan yang terhapus adalah yang terbaru. Kami memperbaikinya dengan mengurutkan berdasarkan nama folder (yang memuat stempel waktu) memakai `sort -r`, kemudian image di-build ulang.
- **Nama container bentrok.** Saat container dijalankan ulang muncul error bahwa nama `foodgo-vm` sudah dipakai, karena container sebelumnya masih hidup. Kami menghentikannya dengan `docker stop foodgo-vm` sebelum menjalankan `docker run` kembali.

## Bukti otomasi berjalan

- Ringkasan hasil (detail lengkap di folder bukti/): Image berhasil di-build dan container berjalan. Log awal menunjukkan urutan proses: data contoh dibuat, script backup disiapkan, jadwal cron didaftarkan, daemon cron aktif, dan backup pertama selesai. Perintah `crontab -l` menampilkan jadwal `* * * * * /opt/provision/backup.sh`, sedangkan `pgrep -a cron` memastikan daemon-nya hidup. Di log, jumlah snapshot bertambah dari 1 hingga 5 kemudian bertahan di angka 5, dan `ls -l /data/backup` hanya berisi 5 snapshot terbaru, jadi mekanisme rotasi terbukti bekerja. Baris `[cron] Backup selesai ...` muncul setiap menit tanpa ada yang menjalankannya manual, artinya backup memang dipicu oleh cron.

**1a. Build image** (`docker build -t foodgo-custom-vm .`)

![Hasil docker build](bukti/1a.png)

**1b. Menjalankan container** (`docker run --rm -it --name foodgo-vm foodgo-custom-vm`). Enam baris pertama log tampil dua kali karena `tail -F` mencetak ulang baris terakhir file log ketika mulai dijalankan.

![Log provisioning saat docker run](bukti/1b.png)

**2. Jadwal cron terdaftar dan daemon cron hidup** (`crontab -l` dan `pgrep -a cron`)

![crontab dan proses cron](bukti/2.png)

**3. Snapshot backup** (`ls -l /data/backup`), hanya 5 snapshot terbaru yang tersimpan

![Daftar snapshot backup](bukti/3.png)

**4. Isi `provision.log`**, jumlah snapshot naik dari 1 sampai 5 lalu tetap 5

![Awal dan akhir provision.log](bukti/4.png)
## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 5 Desember 2026 | Gemini | Tolong berikan ide skenario otomasi sederhana di Linux untuk backup data transaksi layanan pesan-antar beserta alasan pemilihannya dan mekanisme pembuktiannya. | Menyarankan backup otomatis terjadwal menggunakan `cron` dan `rsync` karena bawaan Linux, hemat biaya untuk mitigasi kehilangan data, mudah dibuktikan lewat folder snapshot baru setiap menit (untuk demo), serta dibatasi 5 snapshot terbaru. | Disesuaikan dengan konteks studi kasus pesanan FoodGo dan ditulis ulang menjadi bagian *Pemilihan skenario otomasi* dengan bahasa kelompok sendiri. |
| 5 Desember 2026 | Gemini | Kenapa script `provision.sh` gagal jalan di Docker padahal sudah dibuat di Windows, `cron` tidak otomatis aktif, dan retensi `ls -t` justru menghapus snapshot terbaru? | Menjelaskan perlunya mengubah line ending CRLF ke LF, memanggil daemon `cron` manual di `provision.sh` karena container tanpa `systemd`, serta mengganti pengurutan retensi dari `ls -t` ke `sort -r` karena `rsync -a` menyalin *timestamp* sumber. | Mengubah format file ke LF di VS Code, memperbarui script `provision.sh` dan `backup.sh` sesuai solusi, melakukan build ulang image, lalu mencatat seluruh proses troubleshooting dan hasilnya ke dalam jurnal. |
