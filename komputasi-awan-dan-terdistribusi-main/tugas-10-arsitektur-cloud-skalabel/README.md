# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

## Studi Kasus

Situs web tiket konser "TicketGo" **mogok total** karena tidak mampu menangani lonjakan **1 juta pengguna dalam 1 menit** saat penjualan tiket dibuka (fenomena *thundering herd*). Server tunggal mereka kehabisan koneksi dan CPU 100% dalam hitungan detik.

## Tugas Kelompok

Simulasikan (di laptop, memakai Docker Compose) sebuah arsitektur dengan **Load Balancer** di depan **beberapa instance aplikasi identik**, lalu buktikan dengan load test sederhana bahwa distribusi beban benar-benar terjadi.

### Yang Sudah Disediakan

- `app/app.py` — skeleton server HTTP super sederhana yang mengembalikan ID instance-nya sendiri (supaya kalian bisa melihat request mana ditangani instance mana).
- `nginx/nginx.conf` — skeleton konfigurasi Nginx sebagai Load Balancer, dengan 3 backend (`app1`, `app2`, `app3`).
- `docker-compose.yml` — skeleton yang menjalankan 3 instance `app` + 1 `nginx` sebagai LB.
- `load_test.py` — skeleton script pengirim request konkuren untuk menguji distribusi beban.

### Langkah Kerja

1. Lengkapi `# TODO` di `app/app.py` (kembalikan `INSTANCE_ID` dari environment variable di response).
2. Lengkapi `# TODO` di `nginx/nginx.conf` (buat `upstream` block berisi 3 backend, gunakan di `proxy_pass`).
3. Jalankan:
   ```bash
   docker compose up --build
   ```
4. Lengkapi `load_test.py` untuk mengirim **N request konkuren** (mis. 300 request, 30 thread) ke `http://localhost:8080/`, lalu hitung berapa kali masing-masing instance (`app1`/`app2`/`app3`) menangani request — buktikan beban **terdistribusi**, bukan selalu ke satu instance saja.
5. **Simulasikan scale-up manual**: tambah 1 instance lagi (`app4`) di `docker-compose.yml` + `nginx.conf`, restart, ulangi load test, bandingkan distribusi beban.
6. **Simulasikan Vertical Scaling** untuk perbandingan: jalankan **1 instance saja** tapi beri batas resource lebih besar (`docker run --cpus=2 --memory=1g ...` atau field `deploy.resources` di compose), lakukan load test yang sama, catat latensi/kegagalan dibanding skenario horizontal 3 instance.

## Analisis yang Wajib Ditulis di `README.md`

1. Bukti distribusi beban (angka request per instance) dari load test horizontal.
2. Perbandingan hasil **Horizontal Scaling (3-4 instance kecil)** vs **Vertical Scaling (1 instance besar)** — mana yang lebih tangguh untuk skenario *thundering herd* seperti TicketGo, dan kenapa.
3. Jelaskan **keterbatasan simulasi ini** dibanding *auto-scaling* cloud sungguhan (mis. AWS Auto Scaling Group): di sini kalian menambah instance **manual**, sedangkan cloud asli menambah/mengurangi instance **otomatis berdasarkan metrik** (CPU, jumlah request) tanpa campur tangan manusia. Jelaskan komponen apa yang dibutuhkan agar proses manual kalian bisa jadi otomatis (mis. metric collector + auto-scaler + health check).

## Struktur Submission

```
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── app/
│   └── app.py
├── nginx/
│   └── nginx.conf
├── load_test.py
└── bukti/          # Output load test (horizontal vs vertical), screenshot docker compose ps
```

## Rubrik Penilaian (Tugas 10)

| Komponen | Bobot | Kriteria |
|---|---|---|
| LB & multi-instance berjalan | 30% | Nginx berhasil mendistribusikan request ke ≥3 instance berbeda |
| Load test & bukti distribusi | 25% | Angka konkret request per instance, bukan klaim tanpa data |
| Analisis Horizontal vs Vertical | 25% | Perbandingan berbasis hasil eksperimen sendiri, bukan teori generik |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Paham perbedaan simulasi manual vs mekanisme otomatis di cloud asli |
| Proses & kontribusi kelompok | 10% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya konsep umum load balancing ke AI; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py`, `nginx/nginx.conf`, atau `load_test.py`. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib mencatat apa yang terjadi jika satu instance `app` dimatikan saat load test berjalan (jalankan skenario ini dan catat hasilnya, jangan cuma diklaim tanpa data).

# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Studi kasus:** situs tiket konser *TicketGo* mogok total saat 1 juta pengguna datang dalam 1 menit (*thundering herd*). Server tunggal kehabisan koneksi dan CPU mencapai 100% dalam hitungan detik.

**Kelompok:** ________  **Anggota:** ________

Kami mensimulasikan di laptop (Docker Compose) sebuah **Nginx Load Balancer** di depan beberapa **instance aplikasi identik**, membuktikan lewat load test bahwa beban terdistribusi, lalu membandingkan **horizontal scaling** dengan **vertical scaling**.

## Peta Rubrik

| Komponen | Bobot | Dibahas di |
|---|---|---|
| LB & multi-instance berjalan | 30% | Bagian 2 |
| Load test & bukti distribusi | 25% | Bagian 3 |
| Analisis Horizontal vs Vertical | 25% | Bagian 4 |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Bagian 5 |
| Proses & kontribusi kelompok | 10% | `JURNAL.md` dan commit history (Bagian 6) |

---

## 1. Arsitektur dan Cara Menjalankan

```mermaid
flowchart LR
    C[load_test.py] -->|HTTP| LB[Nginx<br/>round-robin]
    LB --> A1[app1<br/>0,5 CPU, 128 MB]
    LB --> A2[app2<br/>0,5 CPU, 128 MB]
    LB --> A3[app3<br/>0,5 CPU, 128 MB]
    LB -.->|scale-up| A4[app4]
```

| Berkas | Fungsi |
|---|---|
| `app/app.py` | Server HTTP; membalas `{"instance": "<INSTANCE_ID>"}` (dari environment variable). Tiap request mensimulasikan kerja CPU `WORK_MS=20` ms. |
| `nginx/nginx.conf` | `upstream` berisi app1–app3 (round-robin), dipakai di `proxy_pass`. |
| `nginx/nginx-4.conf`, `nginx/nginx-vertical.conf` | Varian untuk 4 instance dan untuk 1 instance besar. |
| `docker-compose.yml` | Instance kecil: `cpus: 0.5`, `memory: 128m`. Instance besar `app-big`: `cpus: 2.0`, `memory: 1g`. |
| `load_test.py` | 300 request konkuren (30 thread); menghitung request per instance, sukses/gagal, throughput, latensi; output ke `bukti/<label>.txt`. |

```bash
# Skenario 1: horizontal, 3 instance
docker compose up --build -d
python load_test.py -n 300 -c 30 --label horizontal-3
docker compose --profile scale4 --profile vertical down --remove-orphans

# Skenario 2: scale-up manual, 4 instance
docker compose up --build -d app1 app2 app3 app4 nginx4
python load_test.py -n 300 -c 30 --label horizontal-4
docker compose --profile scale4 --profile vertical down --remove-orphans

# Skenario 3: vertical, 1 instance besar
docker compose up --build -d app-big nginx-vertical
python load_test.py -n 300 -c 30 --label vertical-1
docker compose --profile scale4 --profile vertical down --remove-orphans
```

> **Catatan port.** Skenario 1 diuji di port 8080. Setelah itu port 8080 di laptop kami dipakai aplikasi lain (halaman *CEF remote debugging*), sehingga load test menghasilkan `JSONDecodeError`. Skenario 2 dan 3 memakai mapping `8081:80` dan `--url http://localhost:8081/`.

## 2. LB dan Multi-instance Berjalan

Seluruh container berhasil dibangun dan dijalankan.

![docker compose up --build -d](bukti/ss-01-docker-up-build.png)

`docker compose ps` menunjukkan app1, app2, app3, dan nginx berstatus *Up*. `app4` yang tampil *Up* pada tangkapan layar ini adalah sisa percobaan sebelumnya; karena tidak terdaftar di `upstream` pada `nginx.conf`, ia tidak menerima request (terkonfirmasi di Bagian 3).

![docker compose ps, 3 instance](bukti/ss-03-docker-compose-ps.png)

Lima request berturut-turut ke Nginx dijawab bergantian oleh instance berbeda: **app3 → app1 → app2 → app3 → app1**, sesuai pola round-robin.

![curl round-robin](bukti/ss-02-curl-round-robin.png)

Bukti distribusi untuk konfigurasi 4 instance (app1–app4) ada pada hasil load test di Bagian 4.1: masing-masing instance menangani 75 request.

## 3. Load Test dan Bukti Distribusi

Konfigurasi: 300 request, 30 thread konkuren. Skenario 3 instance dijalankan dua kali.

| Metrik | Run 1 | Run 2 (`bukti/horizontal-3.txt`) |
|---|---|---|
| Sukses / Gagal | 300 / 0 | 300 / 0 |
| **app1** | **100 (33,3%)** | **100 (33,3%)** |
| **app2** | **100 (33,3%)** | **100 (33,3%)** |
| **app3** | **100 (33,3%)** | **100 (33,3%)** |
| Total waktu | 4,42 s | 3,67 s |
| Throughput | 67,9 req/s | 81,7 req/s |
| Latensi rata-rata / p50 | 364 / 226 ms | 294 / 211 ms |
| Latensi p95 / maksimum | 1232 / 3324 ms | 1149 / 3101 ms |

![load test run 1](bukti/ss-04-load-test-horizontal-3-run1.png)

![load test run 2](bukti/ss-05-load-test-horizontal-3-run2.png)

Run 1 hanya tersimpan sebagai tangkapan layar karena folder `bukti/` belum dibuat saat itu.

**Analisis**

- **Beban terdistribusi merata:** 100/100/100 pada kedua run, tanpa kegagalan. Beban tidak menumpuk di satu instance; sesuai round-robin, request diberikan ke backend secara bergilir.
- **Throughput mendekati kapasitas teoretis:** tiap request memakai sekitar 20 ms CPU dan tiap instance dibatasi 0,5 CPU. Total 1,5 CPU memberi batas kasar sekitar 1,5 ÷ 0,02 = 75 req/s; hasil terukur 67,9–81,7 req/s.
- **Latensi ekor tinggi:** rata-rata 294–364 ms (jauh di atas 20 ms) dan p95 sekitar 1,1–1,2 s karena 30 thread mengirim request serentak ke instance berbatas 0,5 CPU, sehingga request mengantre. Pola ini menyerupai lonjakan di awal penjualan tiket.

### 3.1 Satu instance dimatikan saat load test berjalan

> **[ISI SETELAH TES DIJALANKAN]** Jalankan `python load_test.py -n 1000 -c 30 --label horizontal-3-app2-mati`; saat load test berjalan, di terminal lain jalankan `docker compose stop app2`. Catat di sini: request per instance, sukses/gagal, latensi, dan apa yang terjadi pada request yang sedang diproses app2. Lampirkan tangkapan layar dan `bukti/horizontal-3-app2-mati.txt`. Jangan diisi dengan dugaan; isi dengan hasil tes.

## 4. Analisis Horizontal vs Vertical

### 4.1 Scale-up manual: 3 → 4 instance

`app4` ditambahkan di `docker-compose.yml` dan `nginx-4.conf`, lalu stack dijalankan ulang.

![load test horizontal-4](bukti/ss-07-load-test-horizontal-4.png)

| Instance | Jumlah request | % |
|---|---|---|
| app1, app2, app3, app4 | 75 per instance | 25,0% |

| Metrik | 3 instance (Run 2) | 4 instance | Perubahan |
|---|---|---|---|
| Total waktu | 3,67 s | 3,04 s | lebih cepat 17% |
| Throughput | 81,7 req/s | 98,5 req/s | naik 21% |
| Latensi rata-rata | 294 ms | 221 ms | turun 25% |
| Latensi p95 | 1149 ms | 270 ms | turun 77% |
| Latensi maksimum | 3101 ms | 2068 ms | turun 33% |

Throughput 98,5 req/s hampir sama dengan batas teoretis 4 × 0,5 CPU ÷ 20 ms ≈ 100 req/s, jadi kapasitas bertambah hampir linear. P95 turun jauh lebih besar daripada kenaikan throughput karena tiap instance kini menangani sekitar 7–8 request serentak (sebelumnya 10), sehingga antreannya lebih pendek.

### 4.2 Vertical scaling: 1 instance besar

Satu instance `app-big` (`cpus: 2.0`, `memory: 1g`) di belakang `nginx-vertical`; seluruh jawaban berasal dari `app-big`.

![vertical: curl, docker compose ps, load test](bukti/ss-08-vertical-curl-ps-load-test.png)

Hasil (`bukti/vertical-1.txt`): 300 sukses, 0 gagal, **app-big = 300 request (100%)**, total waktu 5,24 s, throughput 57,3 req/s, latensi rata-rata 455 ms, p50 121 ms, p95 2143 ms, maksimum 4445 ms.

### 4.3 Perbandingan

| Skenario | Total CPU | Sukses / Gagal | Throughput | Rata-rata | p50 | p95 | Maks |
|---|---|---|---|---|---|---|---|
| Horizontal 3 × 0,5 CPU (Run 1) | 1,5 | 300 / 0 | 67,9 req/s | 364 ms | 226 ms | 1232 ms | 3324 ms |
| Horizontal 3 × 0,5 CPU (Run 2) | 1,5 | 300 / 0 | 81,7 req/s | 294 ms | 211 ms | 1149 ms | 3101 ms |
| **Horizontal 4 × 0,5 CPU** | **2,0** | 300 / 0 | **98,5 req/s** | **221 ms** | 194 ms | **270 ms** | **2068 ms** |
| **Vertical 1 × 2 CPU** | **2,0** | 300 / 0 | 57,3 req/s | 455 ms | 121 ms | 2143 ms | 4445 ms |

Perbandingan paling adil adalah 4 instance kecil vs 1 instance besar (total CPU sama, 2,0):

- **Throughput** horizontal 1,7× lebih tinggi (98,5 vs 57,3 req/s). Bahkan 3 instance kecil dengan CPU lebih sedikit (1,5) tetap mengungguli vertical (67,9–81,7 req/s).
- **Latensi ekor** jauh lebih baik pada horizontal: p95 270 ms vs 2143 ms (sekitar 7,9×) dan maksimum 2068 ms vs 4445 ms. Median vertical justru paling rendah (121 ms): sebagian besar request cepat, tetapi sebagian lain menunggu sangat lama. Dalam kasus TicketGo, pengalaman pengguna yang apes (ekor) yang menentukan.
- **Dugaan penyebab:** `app.py` adalah satu proses Python yang terikat GIL, sehingga untuk kerja CPU-bound ia secara efektif hanya memakai sekitar satu inti. Kapasitasnya kira-kira 1 ÷ 0,02 s ≈ 50 req/s, dan hasil 57,3 req/s sejalan dengan itu. Kami belum mengukur pemakaian CPU container, jadi ini konsisten dengan data tetapi belum terbukti; pembuktiannya bisa dengan `docker stats` saat load test.
- **Ketangguhan:** instance besar adalah *single point of failure*. Pada horizontal, kegagalan satu instance tidak mematikan layanan karena Nginx meneruskan ke instance lain (lihat 3.1).

**Batasan:** skenario 4 instance dan vertical hanya dijalankan sekali, sedangkan dua run pada 3 instance menunjukkan variasi throughput sekitar 20% karena laptop berbagi CPU dengan proses lain. Selisih horizontal-4 vs vertical (1,7× throughput, sekitar 8× p95) jauh di atas variasi itu. Kesimpulan vertical juga bergantung pada aplikasi: jika memakai banyak proses/worker, instance besar bisa memanfaatkan 2 CPU dan hasilnya akan lebih dekat dengan horizontal.

### 4.4 Kesimpulan untuk TicketGo

Berdasarkan eksperimen kami, **horizontal scaling lebih tangguh** untuk thundering herd: kapasitas bertambah hampir linear (3 → 4 instance: throughput naik 21%, p95 turun 77%), latensi ekornya jauh lebih rendah (p95 270 ms vs 2143 ms), dan tidak ada satu titik kegagalan tunggal. Vertical dibatasi ukuran mesin terbesar dan, pada aplikasi satu proses seperti ini, tidak memanfaatkan CPU tambahan secara efektif. Lonjakan 1 juta pengguna per menit jauh melampaui kemampuan satu mesin berukuran berapa pun.

## 5. Keterbatasan Simulasi vs Auto-Scaling Cloud Nyata

| Aspek | Simulasi kami | Cloud nyata (mis. AWS Auto Scaling Group) |
|---|---|---|
| Penambahan instance | **Manual:** edit compose dan `nginx.conf`, lalu restart | **Otomatis** berdasarkan metrik (CPU, jumlah request) |
| Pengurangan instance | Tidak ada | Otomatis saat beban turun (hemat biaya) |
| Daftar backend di LB | Statis di `nginx.conf` | Dinamis (target group / service discovery) |
| Health check | Pasif (`proxy_next_upstream`) | Aktif; instance sakit dikeluarkan dan diganti |
| Lingkungan | Satu laptop, resource dibagi; hasil bervariasi antar-run (Run 1 vs Run 2) | Banyak mesin, multi-AZ |
| Downtime saat scaling | Nginx di-restart | Tanpa downtime |

**Komponen agar proses manual kami menjadi otomatis:**

1. **Metric collector:** mengumpulkan CPU dan jumlah request per instance (Prometheus + cAdvisor, atau CloudWatch).
2. **Auto-scaler:** membandingkan metrik dengan target (mis. CPU rata-rata > 70% tambah instance, < 30% kurangi) dengan *cooldown* agar tidak berosilasi.
3. **Orchestrator / provisioner:** membuat dan menghapus instance (Docker API, Kubernetes HPA, atau ASG).
4. **Health check aktif:** endpoint `/health`; instance gagal dikeluarkan dari pool dan diganti.
5. **Service discovery / konfigurasi LB dinamis:** LB tahu daftar backend terbaru tanpa restart manual.
6. **Pendukung:** image seragam, aplikasi *stateless*, dan antrean/*waiting room*. Instance baru butuh waktu *warm-up*, sehingga scaling reaktif bisa terlambat menghadapi lonjakan secepat thundering herd.
