# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance

- Kendala saat konfigurasi upstream: `upstream backend_app` diisi `server app1:5000;`, `app2:5000;`, `app3:5000;` dan dipakai di `proxy_pass http://backend_app;`. Nama host memakai nama service di Docker Compose, sehingga Nginx menemukan tiap instance lewat DNS internal Docker. Setelah `docker compose up --build -d`, `curl.exe` bergantian dijawab app3, app1, app2, app3, app1, jadi konfigurasi dasar langsung berfungsi.
- Kendala 1, Docker belum menyala: `docker compose up` gagal dengan pesan `failed to connect to the docker API ... dockerDesktopLinuxEngine`. Solusi: menyalakan Docker Desktop dan menunggu status *Engine running*.
- Kendala 2, folder `bukti/` belum ada: output load test tidak tersimpan (`FileNotFoundError: bukti/horizontal-3.txt`) dan `docker compose ps > bukti/...` gagal. Solusi: membuat folder `bukti` lewat terminal, lalu mengulang load test. Output run pertama hanya ada sebagai screenshot.
- Kendala 3, port 8080 dipakai aplikasi lain: `curl` ke `localhost:8080` menampilkan halaman *CEF remote debugging*, dan load test menghasilkan `JSONDecodeError` pada 300 request. `netstat -ano | findstr :8080` menunjukkan proses lain (bukan Docker) yang mendengarkan di port itu. Solusi: mapping port Nginx diganti menjadi `8081:80` dan load test memakai `--url http://localhost:8081/`.
- Kendala 4, `nginx-4.conf` terbaca sebagai folder: `docker compose up` gagal dengan error mount (`not a directory ... Are you trying to mount a directory onto a file`). Penyebabnya file `nginx-4.conf` belum ada, sehingga Docker membuat folder dengan nama itu. Solusi: menghapus folder tersebut, membuat ulang `nginx-4.conf` dan `nginx-vertical.conf` sebagai file, lalu memastikan lewat `Get-ChildItem nginx` bahwa keduanya berawalan `-a----`.
- Kendala 5, sisa container lama: `app4` dari percobaan sebelumnya masih *Up* selama 5 jam, dan `docker compose down` biasa tidak mematikan service ber-profile (`app4`, `nginx4`, `app-big`, `nginx-vertical`). Solusi: memakai `docker compose --profile scale4 --profile vertical down --remove-orphans` setiap pindah skenario.

## Hasil Load Test Horizontal (3 instance)

- Distribusi request per instance: 300 request, 30 thread, 0 gagal. **app1 = 100, app2 = 100, app3 = 100 (masing-masing 33,3%)**, sama pada kedua run. Hasil run 2 (`bukti/horizontal-3.txt`): total waktu 3,67 s, throughput 81,7 req/s, latensi rata-rata 294 ms, p50 211 ms, p95 1149 ms, maksimum 3101 ms. Run 1: 4,42 s, 67,9 req/s, rata-rata 364 ms, p95 1232 ms, maksimum 3324 ms. Bukti bahwa beban terdistribusi merata (round-robin) dan tidak menumpuk di satu instance.

## Hasil Setelah Scale-up (4 instance)

- Distribusi request per instance: **app1 = 75, app2 = 75, app3 = 75, app4 = 75 (masing-masing 25,0%)**, 0 gagal. Total waktu 3,04 s, throughput 98,5 req/s, latensi rata-rata 221 ms, p50 194 ms, p95 270 ms, maksimum 2068 ms. Dibanding 3 instance (run 2): throughput naik 21%, latensi rata-rata turun 25%, p95 turun 77%. Throughput hampir sama dengan batas teoretis sekitar 100 req/s (4 × 0,5 CPU ÷ 20 ms).

## Hasil Vertical Scaling (1 instance besar)

- Latensi/kegagalan dibanding horizontal: satu instance `app-big` (2 CPU, 1 GB) menangani seluruh 300 request (100%), 0 gagal. Total waktu 5,24 s, throughput 57,3 req/s, latensi rata-rata 455 ms, p50 121 ms, p95 2143 ms, maksimum 4445 ms. Dibanding horizontal 4 instance dengan total CPU yang sama (2,0): throughput sekitar 1,7× lebih rendah, p95 sekitar 7,9× lebih buruk, dan maksimum 4445 ms vs 2068 ms. Tidak ada kegagalan di kedua skenario, tetapi vertical lebih lambat pada latensi ekor. Dugaan penyebabnya: aplikasi Python satu proses (GIL) tidak memakai CPU tambahan secara efektif; dugaan ini belum diukur langsung lewat `docker stats`.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.


# Jurnal Penggunaan AI

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 1 Des 2026 | ChatGPT | Apa saja aspek yang bisa dibandingkan antara horizontal dan vertical scaling untuk web yang kebanjiran request?"| AI menyebut aspek: kapasitas, latensi, ketahanan saat satu server mati, biaya, dan batas atas ukuran mesin. | Saya memilih tiga aspek (throughput, latensi p95, ketahanan) sebagai kerangka analisis, lalu mengisinya dengan angka dari load test saya sendiri. |
| 1 Des 2026 | ChatGPT | Komponen apa saja yang biasanya ada di auto-scaling cloud? | AI menyebut metric collector, auto-scaler, health check, dan service discovery. | Saya mencari penjelasan tiap komponen di dokumentasi AWS Auto Scaling, lalu menulis perbandingannya dengan simulasi kami dengan kalimat sendiri. |

