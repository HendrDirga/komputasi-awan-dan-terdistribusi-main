#!/bin/bash
# Tugas 11 - Script Otomasi Perusahaan
#
# Skenario terpilih: 1. Backup otomatis terjadwal
# Data pesanan FoodGo di /data/penting di-backup ke /data/backup oleh cron
# (setiap menit agar mudah dibuktikan; di produksi cukup mis. tiap malam jam 02:00).

set -euo pipefail

LOG_FILE="/opt/provision/provision.log"
SOURCE_DIR="/data/penting"
BACKUP_DIR="/data/backup"
BACKUP_SCRIPT="/opt/provision/backup.sh"
CRON_SCHEDULE="* * * * *"   # produksi contoh: "0 2 * * *" (tiap hari 02:00)

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

log "Provisioning dimulai - simulasi VM baru menyala"

# --- 1. Siapkan folder dan data contoh ---------------------------------------
mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"

if [ -z "$(ls -A "$SOURCE_DIR")" ]; then
    cat > "$SOURCE_DIR/pesanan.csv" <<'EOF'
id_pesanan,pelanggan,menu,total
FG-001,Andi,Nasi Goreng,25000
FG-002,Sari,Ayam Geprek,22000
FG-003,Budi,Mie Ayam,18000
EOF
    log "Data contoh dibuat di $SOURCE_DIR"
fi

# --- 2. Buat script backup yang akan dipanggil cron --------------------------
# Heredoc diberi tanda kutip ('EOF') supaya variabel baru dievaluasi saat backup berjalan.
cat > "$BACKUP_SCRIPT" <<'EOF'
#!/bin/bash
set -euo pipefail

SOURCE_DIR="/data/penting"
BACKUP_DIR="/data/backup"
LOG_FILE="/opt/provision/provision.log"
KEEP=5   # simpan 5 snapshot terbaru saja

TARGET="$BACKUP_DIR/backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$TARGET"
rsync -a "$SOURCE_DIR"/ "$TARGET"/

# Retensi: hapus snapshot yang lebih lama dari batas KEEP.
# Diurutkan berdasarkan NAMA (berisi stempel waktu), bukan mtime, karena rsync -a
# menyalin mtime folder sumber sehingga semua snapshot tampak berumur sama.
ls -1d "$BACKUP_DIR"/backup-* | sort -r | tail -n +$((KEEP + 1)) | xargs -r rm -rf

JUMLAH=$(ls -1d "$BACKUP_DIR"/backup-* | wc -l)
echo "$(date '+%Y-%m-%d %H:%M:%S') - [cron] Backup selesai ke $TARGET ($JUMLAH snapshot tersimpan)" >> "$LOG_FILE"
EOF
chmod +x "$BACKUP_SCRIPT"
log "Script backup dibuat di $BACKUP_SCRIPT"

# --- 3. Daftarkan jadwal cron -------------------------------------------------
echo "$CRON_SCHEDULE $BACKUP_SCRIPT" | crontab -
log "Jadwal cron terdaftar: $CRON_SCHEDULE"

# --- 4. Jalankan daemon cron (container tidak punya systemd) -----------------
cron
sleep 1
if pgrep -x cron > /dev/null; then
    log "Daemon cron berjalan"
else
    log "ERROR: daemon cron gagal berjalan"
    exit 1
fi

# --- 5. Backup pertama langsung dijalankan sebagai bukti awal ----------------
"$BACKUP_SCRIPT"

log "Provisioning selesai"

# Jaga container tetap hidup dan tampilkan log secara live
# (hasil backup dari cron ikut muncul di terminal).
exec tail -F "$LOG_FILE"