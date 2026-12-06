# Simulasi "VM Linux kustom" - pakai base image OS penuh, BUKAN slim/alpine,
# supaya mendekati pengalaman provisioning VM (banyak tool tersedia).
FROM ubuntu:22.04

# Mencegah apt meminta input interaktif saat build (mis. dialog tzdata/debconf).
ENV DEBIAN_FRONTEND=noninteractive

# TODO 1: install tool yang dibutuhkan script otomasi kalian.
# Skenario: backup otomatis terjadwal -> butuh cron (penjadwal) dan rsync (salin/sinkron folder).
# curl = tool umum admin server, procps = menyediakan ps/pgrep untuk verifikasi proses cron.
RUN apt-get update && apt-get install -y cron rsync curl procps && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

COPY provision.sh .
RUN chmod +x provision.sh

# TODO 2: entrypoint menjalankan provision.sh saat container start
# (simulasi user-data script yang jalan otomatis saat VM cloud pertama kali menyala).
ENTRYPOINT ["./provision.sh"]