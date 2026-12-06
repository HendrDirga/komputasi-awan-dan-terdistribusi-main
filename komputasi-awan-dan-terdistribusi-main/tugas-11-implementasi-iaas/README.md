# Tugas 11 (Pekan 11) — Implementasi IaaS

**Materi terkait:** Infrastructure as a Service (IaaS).

## Studi Kasus

Sebuah perusahaan butuh **server Linux kustom** untuk menjalankan script otomasi internal (mis. backup rutin, pembersihan log, health check) dengan **biaya minimal**.

## Kenapa Docker, Bukan AWS/Azure Free Tier?

Materi IaaS biasanya diajarkan dengan provisioning VM sungguhan di AWS EC2/Azure Free Tier. Di kelas ini, kita **sengaja mengganti dengan Docker container** sebagai simulasi VM, supaya:
- Tidak ada risiko tidak sengaja kena biaya (VM cloud tetap bisa menagih walau "free tier" jika lupa dimatikan, kena data transfer, dsb).
- Tidak perlu kartu kredit/verifikasi identitas untuk daftar akun cloud.
- Semua bisa dikerjakan offline di laptop, kapan saja, tanpa kuota internet besar.

**Konsekuensi yang harus kalian sadari dan analisis** (bagian penting dari penilaian tugas ini): container Docker **bukan virtualisasi penuh** seperti VM sungguhan — container berbagi kernel dengan host, sedangkan VM (baik on-premise via VirtualBox maupun di cloud) punya kernel sendiri yang terisolasi penuh lewat hypervisor. Ini akan kalian bahas di bagian analisis.

## Tugas Kelompok

1. Buat `Dockerfile` yang mensimulasikan "VM Linux kustom" — mulai dari base image OS penuh (bukan `-slim`/`-alpine`), lalu install tools yang dibutuhkan skrip otomasi kalian (mis. `cron`, `rsync`, `curl`).
2. Tulis `provision.sh` — script Bash otomasi **perusahaan** yang benar-benar berguna, pilih salah satu skenario (atau buat versi kalian sendiri, jelaskan di README):
   - **Backup otomatis**: mem-backup sebuah folder ke folder lain terjadwal (pakai `cron`).
   - **Log rotation & cleanup**: menghapus/mengompres log lebih dari N hari.
   - **Health check**: mengecek periodik apakah sebuah service (mis. port tertentu) masih hidup, dan mencatat ke file log jika mati.
3. `Dockerfile` harus meng-copy `provision.sh` ke dalam image dan menjalankannya sebagai bagian dari startup container (simulasi: begitu "VM" menyala, otomasi langsung aktif — seperti *user data script* di EC2).
4. Buktikan otomasi benar-benar berjalan di dalam container (mis. tunjukkan file backup baru muncul, atau log rotation terjadi, atau health check mendeteksi service mati) — screenshot/log di `bukti/`.

## Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

## Analisis yang Wajib Ditulis di `README.md`

1. Jelaskan mengapa skenario ini termasuk **IaaS** (bukan PaaS/SaaS) — kaitkan dengan siapa yang bertanggung jawab mengelola apa (OS, runtime, aplikasi) di model IaaS.

Ciri utama IaaS adalah penyedia cloud hanya menyewakan infrastruktur dasarnya: server fisik, jaringan, penyimpanan, dan lapisan virtualisasi. Yang diterima pelanggan adalah mesin virtual mentah, sehingga seluruh pengelolaan di atasnya ada di tangan pelanggan, mulai dari OS dan tambalan keamanannya, paket yang dipasang, aplikasi, hingga data dan cadangannya.

Skenario backup kami mengikuti pembagian itu. Pihak perusahaan yang memilih Ubuntu sebagai OS, memasang `cron` dan `rsync`, menyusun `provision.sh`, mengatur frekuensi backup serta batas 5 snapshot, dan menjaga keamanan data yang disalin. Penyedia cloud tidak mengurus satu pun dari hal-hal tersebut.

| Lapisan | Penanggung jawab | Dalam skenario ini |
|---|---|---|
| Perangkat keras, jaringan fisik, hypervisor | Penyedia cloud | Dianggap sudah disediakan |
| Sistem operasi dan pembaruannya | **Perusahaan** | Ubuntu 22.04 dipilih dan diurus sendiri |
| Runtime dan paket tambahan | **Perusahaan** | Pemasangan `cron`, `rsync`, `curl`, `procps` |
| Aplikasi/script dan data | **Perusahaan** | `provision.sh`, `backup.sh`, data pesanan |

Jika dibandingkan dengan **PaaS** seperti Elastic Beanstalk atau Heroku, perbedaannya jelas: di PaaS, OS dan runtime sudah diurus penyedia sehingga pelanggan cukup mengunggah kode, sedangkan di sini kami sendiri yang menyiapkan OS dan paketnya. Dibandingkan **SaaS**, yang berupa aplikasi siap pakai, mekanisme backup di sini kami bangun sendiri dari nol di atas server kosong.

2. Jelaskan **perbedaan Docker container vs VM sungguhan** (isolasi kernel, overhead, use case mana yang lebih cocok untuk container vs VM) — dan kapan simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli (mis. jika perusahaan butuh kernel Linux custom atau OS berbeda dari host).

Selisih paling mendasar ada pada tingkat isolasinya. Sebuah VM berjalan di atas hypervisor dengan kernel dan OS tamu miliknya sendiri, sehingga terpisah sepenuhnya dari host maupun VM lain. Container hanya menyekat proses memakai namespace dan cgroups, dan seluruhnya menumpang pada kernel host. Kami mengalaminya sendiri: karena Docker Desktop di Windows memakai WSL 2, kernel yang menjalankan container kami adalah kernel Linux dari WSL, bukan kernel bawaan Ubuntu 22.04 yang ada di image.

| Aspek | Container Docker | VM sungguhan |
|---|---|---|
| Kernel | Dipakai bersama host | Dimiliki tiap VM |
| Isolasi | Pada tingkat proses, relatif tipis | Pada tingkat hardware virtual, lebih ketat |
| Beban sumber daya | Ringan: image puluhan hingga ratusan MB, menyala dalam hitungan detik | Berat: disk beberapa GB, RAM dipesan tetap, boot lebih lambat |
| Penyimpanan data | Hilang bersama container kecuali memakai volume | Disk virtual yang awet, misalnya EBS |
| Manajemen proses | Umumnya satu proses utama tanpa systemd | OS utuh dengan systemd dan banyak layanan |

Container paling pas untuk microservice, aplikasi tanpa state, pipeline CI/CD, lingkungan pengembangan yang harus seragam dan mudah dibuat ulang, serta kebutuhan scale-up yang cepat. VM lebih tepat untuk beban kerja yang memerlukan isolasi ketat antar pengguna, aplikasi lawas yang bergantung pada OS lengkap, server berumur panjang yang menyimpan data, atau kebutuhan OS dan kernel yang berlainan dari host.

**Situasi ketika simulasi Docker ini kurang mewakili IaaS yang sebenarnya:**

- **Butuh kernel khusus atau OS lain.** Modul kernel tertentu, versi kernel spesifik, atau OS non-Linux seperti Windows Server tidak bisa dipenuhi container, karena kernelnya milik host.
- **Tidak ada init system.** Dalam simulasi ini kami harus menyalakan daemon `cron` secara manual lewat `provision.sh`, sementara pada VM asli `systemd` mengaktifkannya sendiri dan menghidupkannya kembali bila berhenti.
- **Letak dan keawetan backup.** Hasil backup tersimpan di filesystem container yang sama dengan data sumbernya dan lenyap ketika container dihentikan (`--rm`). Pada VM cloud, backup semestinya disimpan di volume terpisah atau object storage seperti S3 agar tetap ada walaupun instance mati.
- **Komponen infrastruktur cloud tidak ikut disimulasikan,** seperti security group, VPC, IP publik, key pair SSH, IAM role, snapshot disk, dan cara kerja *user data* yang sesungguhnya.
- **Tidak ada pemesanan spesifikasi.** CPU, RAM, dan disk tidak dipilih seperti saat membuat VM; container memakai sumber daya host kecuali dibatasi secara manual.

3. Estimasi kasar: jika ini benar-benar di-deploy ke VM cloud (mis. AWS EC2 t2.micro Free Tier), instance seperti apa yang dibutuhkan dan berapa biayanya jika keluar dari batas free tier?

**Instance yang diperlukan.** Pekerjaan kami sangat ringan, yaitu menjalankan cron dan menyalin data berukuran kecil dengan rsync. Karena itu **EC2 t2.micro** (1 vCPU, 1 GiB RAM) seperti contoh pada soal sudah mencukupi. **t3.micro** (2 vCPU, 1 GiB) juga bisa dipakai dengan harga yang mirip atau sedikit lebih murah. Untuk penyimpanan, cukup **EBS gp3 sekitar 8 GB** untuk OS dan data. Bila data membesar, cukup volume yang diperbesar tanpa perlu mengganti instance.

**Free tier.** Akun AWS yang dibuat sebelum 15 Juli 2025 mendapat skema lama berupa 750 jam per bulan untuk instance kelas micro selama 12 bulan, yang cukup untuk satu instance menyala nonstop. Akun yang dibuat sesudahnya umumnya memakai skema berbasis kredit, jadi ketentuannya perlu dicek di halaman AWS Free Tier.

**Biaya setelah melewati free tier** (perkiraan untuk instance yang menyala terus selama sekitar 730 jam per bulan, di region Asia Pasifik terdekat):

| Komponen | Perkiraan per bulan |
|---|---|
| t3.micro on-demand (± US$0,013/jam) | ± US$9,6 |
| EBS gp3 8 GB (± US$0,08–0,10/GB) | ± US$0,7 |
| IPv4 publik (US$0,005/jam) | ± US$3,7 |
| Transfer data keluar (kecil, biasanya masih dalam kuota gratis) | ± US$0–1 |
| **Total** | **± US$14–15** |

Dengan asumsi kurs sekitar Rp17.000 per dolar, totalnya kurang lebih **Rp220–240 ribu per bulan**. Sebagai gambaran, di region us-east-1 harga t3.micro hanya sekitar US$7,6 per bulan, jadi biaya dapat ditekan jika jarak region tidak menjadi masalah. Pemakaian jangka panjang juga bisa dihemat dengan Savings Plan atau Reserved Instance. Semua angka di atas hanyalah taksiran, karena harga dapat berubah dan berbeda antar region, sehingga perlu dihitung ulang dengan **AWS Pricing Calculator** sebelum dipakai untuk menyusun anggaran


## Struktur Submission

```
tugas-11-implementasi-iaas/
├── README.md      # Analisis IaaS + perbedaan Docker vs VM
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/          # Bukti otomasi berjalan (log, screenshot)
```

## Rubrik Penilaian (Tugas 11)

| Komponen | Bobot | Kriteria |
|---|---|---|
| `Dockerfile` valid & ter-build | 20% | Image berhasil dibangun dari base OS penuh |
| Script otomasi benar-benar berfungsi | 35% | Bukti nyata (log/screenshot) otomasi berjalan sesuai skenario dipilih |
| Analisis IaaS & keterbatasan simulasi Docker | 30% | Paham perbedaan container vs VM, bukan sekadar definisi |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; **tidak boleh** meminta AI menuliskan isi `provision.sh` atau `Dockerfile` secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).
