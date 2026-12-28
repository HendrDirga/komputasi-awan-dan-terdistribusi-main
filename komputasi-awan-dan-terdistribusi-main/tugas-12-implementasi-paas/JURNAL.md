# Jurnal Proses — Tugas 12
 
## Platform PaaS dipilih
 
- **Nama platform & alasan:** PythonAnywhere (free tier "Beginner"). Awalnya kami mencoba Render, tetapi saat membuat Web Service muncul permintaan kartu kredit untuk verifikasi. Kami pindah ke PythonAnywhere karena bisa dipakai tanpa kartu kredit dan mendukung aplikasi Flask lewat konfigurasi WSGI.
 
## Kendala saat deploy
 
1. **Render meminta kartu kredit.** ternyata membutuhkan "Add Card" walaupun memilih instance Free. Solusi: pindah ke PythonAnywhere.

## Link aplikasi aktif
 
- https://hendradirgadwi.pythonanywhere.com
- Health check: https://hendradirgadwi.pythonanywhere.com/health

## Perbandingan Implementasi Tugas 11 dan Tugas 12

Pada Tugas 11, kelompok melakukan simulasi pengelolaan lingkungan server menggunakan Docker dengan image Ubuntu 22.04. Konfigurasi lingkungan dilakukan melalui Dockerfile dan `provision.sh`, termasuk pemasangan cron, rsync, curl, dan procps.

Pada Tugas 12, kelompok mengembangkan aplikasi web menggunakan Flask dan menyiapkannya pada PythonAnywhere. Konfigurasi aplikasi dilakukan melalui fasilitas Web App dan WSGI. Dependency aplikasi dicantumkan pada `requirements.txt`.

| Aspek | Tugas 11 – IaaS (Simulasi Docker) | Tugas 12 – PaaS (PythonAnywhere) |
|---|---|---|
| Lingkungan | Container dengan image Ubuntu 22.04 | Lingkungan aplikasi Python yang disediakan platform |
| Konfigurasi lingkungan | Dockerfile dan `provision.sh` | Dashboard dan konfigurasi Web App |
| Instalasi perangkat lunak | Mengatur cron, rsync, curl, dan procps di container | Mengatur dependency aplikasi Python |
| Runtime aplikasi | Lingkungan container disiapkan kelompok | Menggunakan runtime yang disediakan platform |
| Deployment | Menjalankan dan mengelola container | Mengatur aplikasi melalui Web App dan WSGI |
| Pengelolaan OS | Kelompok mengatur image dan isi container; host dikelola penyedia mesin | OS dan infrastruktur dasar platform dikelola penyedia |
| Fleksibilitas | Lebih leluasa mengatur isi lingkungan container | Mengikuti runtime, fitur, dan batasan platform |
| Kompleksitas | Membutuhkan konfigurasi lingkungan lebih banyak | Sebagian pengelolaan server diabstraksikan platform |

**Catatan:** Tugas 11 menggunakan Docker sebagai simulasi lingkungan yang menyerupai pengelolaan server. Docker container bukan virtual machine penuh dan berbagi kernel dengan sistem host. Perbandingan ini tidak menyatakan bahwa kelompok telah menggunakan layanan IaaS cloud secara langsung.

## 2. Analisis Shared Responsibility

Shared Responsibility merupakan pembagian tanggung jawab antara pengguna layanan dan penyedia platform. Pada PaaS, penyedia mengelola infrastruktur dan komponen platform, sedangkan pengguna tetap bertanggung jawab terhadap aplikasi, konfigurasi yang dibuat, serta data yang dikelola.

| Komponen | Tanggung jawab kelompok/pengguna | Tanggung jawab penyedia platform |
|---|---|---|
| Infrastruktur fisik | Tidak mengelola perangkat fisik | Menyediakan dan memelihara infrastruktur fisik |
| Sistem operasi platform | Menggunakan lingkungan yang tersedia dan mengikuti batasannya | Mengelola sistem operasi pada lingkungan platform |
| Komponen platform dan server | Mengatur aplikasi melalui fitur yang disediakan | Mengelola komponen platform yang menjadi bagian layanan |
| Source code | Menulis, menguji, dan memelihara kode Flask | Menyediakan platform untuk menjalankan aplikasi |
| Dependency aplikasi | Menentukan dependency melalui `requirements.txt` | Menyediakan lingkungan runtime yang didukung |
| Konfigurasi aplikasi | Mengatur konfigurasi aplikasi dan WSGI | Menyediakan fasilitas konfigurasi |
| Keamanan aplikasi | Menjaga keamanan kode, kredensial, dan konfigurasi | Menjaga keamanan infrastruktur dan layanan platform |
| Data dan backup | Mengelola data serta menentukan kebutuhan backup | Menyediakan layanan penyimpanan sesuai fasilitas platform |

Penggunaan PaaS mengurangi pekerjaan kelompok dalam mengelola sistem operasi dan infrastruktur dasar. Namun, kelompok tetap harus memastikan source code, dependency, konfigurasi, dan data aplikasi dikelola dengan benar. Pembagian tanggung jawab secara spesifik tetap mengikuti ketentuan layanan PythonAnywhere yang digunakan.

## 3. Keterbatasan PaaS dan Kapan IaaS Lebih Tepat

PaaS memudahkan deployment karena pengguna tidak perlu mengelola seluruh infrastruktur server secara langsung. Meskipun demikian, pengguna memiliki keterbatasan dalam mengakses sistem operasi dan mengubah komponen dasar platform.

Beberapa keterbatasan PaaS yang perlu dipertimbangkan:

1. **Akses sistem operasi terbatas.** Pengguna umumnya tidak memiliki kebebasan yang sama seperti administrator pada server sendiri untuk mengubah konfigurasi sistem operasi.
2. **Dukungan library dan driver tidak selalu tersedia.** Aplikasi yang membutuhkan library tingkat sistem, driver khusus, atau dependensi tertentu dapat mengalami kendala apabila komponen tersebut tidak didukung platform.
3. **Konfigurasi server mengikuti fasilitas platform.** Pengguna hanya dapat mengatur bagian yang disediakan melalui layanan PaaS.
4. **Ketergantungan pada penyedia layanan.** Fitur, batas penggunaan, runtime, dan kebijakan platform dapat memengaruhi cara aplikasi dijalankan.

IaaS dapat lebih tepat apabila aplikasi membutuhkan kontrol lebih besar terhadap sistem operasi, akses administrator, konfigurasi jaringan khusus, atau instalasi perangkat lunak tingkat sistem yang tidak tersedia pada PaaS. Custom container dapat menjadi alternatif untuk membawa dependency dan konfigurasi aplikasi sendiri apabila platform mendukungnya. Namun, container tidak otomatis menghilangkan seluruh batasan platform.

Untuk aplikasi Flask sederhana seperti yang dikerjakan pada Tugas 12, PaaS dapat menjadi pilihan praktis selama runtime dan fitur yang dibutuhkan tersedia. Jika kebutuhan aplikasi berkembang dan memerlukan kontrol sistem yang lebih luas, kelompok dapat mempertimbangkan IaaS atau platform yang mendukung custom container.

 
## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 28/12/2026 | Chatgpt | Apa saja aspek yang perlu dibandingkan antara implementasi IaaS pada Tugas 11 menggunakan Docker dan implementasi PaaS pada Tugas 12 menggunakan PythonAnywhere? Berikan ide pembahasan tanpa membuat kesimpulan akhir. | AI menyarankan membandingkan pengelolaan sistem operasi, konfigurasi server, instalasi dependency, deployment, fleksibilitas, dan tanggung jawab pengguna. | Kelompok memeriksa kembali implementasi Tugas 11 dan Tugas 12, kemudian menentukan aspek yang benar-benar sesuai dengan pengerjaan kelompok. |
