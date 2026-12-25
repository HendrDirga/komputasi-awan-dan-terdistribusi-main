"""
Tugas 12 - Aplikasi Flask sederhana untuk deployment ke Render (PaaS).
Kelompok: Cemara
"""

import datetime
import os

from flask import Flask, jsonify

app = Flask(__name__)

NAMA_KELOMPOK = "Cemara"


@app.route("/", methods=["GET"])
def index():
    """Menampilkan identitas kelompok dan waktu server."""a
    waktu_server = datetime.datetime.now(datetime.timezone.utc).astimezone()
    return f"""
    <!doctype html>
    <html lang="id">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Tugas 12 - Kelompok {NAMA_KELOMPOK}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                max-width: 760px;
                margin: 12vh auto;
                padding: 24px;
                color: #1f2937;
                background: #f3f4f6;
            }}
            main {{
                background: white;
                border-radius: 14px;
                padding: 32px;
                box-shadow: 0 8px 24px rgba(0,0,0,.08);
            }}
            h1 {{ color: #166534; }}
            code {{ background: #f3f4f6; padding: 3px 7px; border-radius: 5px; }}
            a {{ color: #166534; }}
        </style>
    </head>
    <body>
        <main>
            <h1>Aplikasi PaaS Kelompok {NAMA_KELOMPOK}</h1>
            <p>Aplikasi Flask berhasil dijalankan.</p>
            <p><strong>Nama kelompok:</strong> {NAMA_KELOMPOK}</p>
            <p><strong>Waktu server:</strong> {waktu_server.isoformat(timespec="seconds")}</p>
            <p><strong>Status:</strong> Berjalan</p>
            <p>Health check: <a href="/health"><code>/health</code></a></p>
        </main>
    </body>
    </html>
    """


@app.route("/health", methods=["GET"])
def health():
    """Endpoint pemeriksaan kesehatan aplikasi dalam format JSON."""
    waktu_server = datetime.datetime.now(datetime.timezone.utc).isoformat(
        timespec="seconds"
    )
    return jsonify({
        "status": "ok",
        "kelompok": NAMA_KELOMPOK,
        "timestamp": waktu_server,
    }), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
