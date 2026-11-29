"""Aplikasi web Flask untuk Asisten Konsultasi Karier IT.

Menjalankan:   python app.py        lalu buka http://127.0.0.1:5000
Variabel opsional: SECRET_KEY (kunci cookie sesi), PORT, FLASK_DEBUG=1.

Status percakapan tiap pengguna disimpan di memori server (dict sesi) dan dikaitkan dengan cookie
sesi yang ditandatangani. Prototipe akademik: sesi hilang bila server dimulai ulang, dan jumlah
sesi dibatasi (yang paling lama tidak dipakai dibuang).
"""
import os
import secrets
import threading
import uuid
from collections import OrderedDict

from flask import Flask, jsonify, render_template, request, session

from chatbot import config
from chatbot.dialog_manager import LABEL_INTENT, DialogManager

MAX_SESI = 500
ATRIBUT_PENDEK = {"logika": "Logika", "mat_stat": "Mat-Stat", "visual": "Visual", "ketelitian": "Teliti",
                  "komunikasi": "Komunikasi", "keamanan": "Keamanan", "infrastruktur": "Infra", "data": "Data"}

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=16 * 1024,
    JSON_AS_ASCII=False,
)

app.json.sort_keys = False      # pertahankan urutan peringkat pada JSON

dm = DialogManager()
_sesi = OrderedDict()
_kunci = threading.Lock()


def _state():
    """Ambil (atau buat) status percakapan milik pengunjung ini."""
    with _kunci:
        sid = session.get("sid")
        if sid not in _sesi:
            sid = uuid.uuid4().hex
            session["sid"] = sid
            _sesi[sid] = dm.new_session()
        _sesi.move_to_end(sid)
        while len(_sesi) > MAX_SESI:
            _sesi.popitem(last=False)
        return _sesi[sid]


def _progress(state):
    mode, total = state["mode"], len(dm.pertanyaan)
    if mode == "konsultasi":
        return {"mode": mode, "langkah": state["q_index"] + 1, "total": total, "label": "Pertanyaan %d dari %d" % (state["q_index"] + 1, total)}
    if mode == "teks_bebas":
        return {"mode": mode, "langkah": total, "total": total, "label": "Cerita bebas (boleh dilewati)"}
    if mode == "pembeda":
        return {"mode": mode, "langkah": total, "total": total, "label": "Satu pertanyaan penentu"}
    return None


def _kirim(resp, state):
    resp["progress"] = _progress(state)
    resp["konteks"] = [dm.careers[c]["nama"] for c in state["konteks_karier"]]
    return jsonify(resp)


@app.after_request
def _header_keamanan(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Referrer-Policy", "no-referrer")
    resp.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; "
        "base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
    if request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/info")
def info():
    return jsonify({
        "jumlah_pertanyaan": len(dm.pertanyaan),
        "batas_karakter": config.TEXT_MAX_LEN,
        "karier": [{"id": c["id"], "nama": c["nama"]} for c in dm.careers.values()],
        "atribut": [{"key": a, "label": dm.label[a], "pendek": ATRIBUT_PENDEK[a]} for a in dm.urutan],
        "label_intent": LABEL_INTENT,
        "ambang": {"intent": config.INTENT_THRESHOLD, "margin_intent": config.AMBIGUITY_MARGIN_INTENT},
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("pesan"), str):
        return jsonify({"error": "Kirim JSON dengan field 'pesan' berisi teks.", "kode": "pesan_tidak_valid"}), 400
    state = _state()
    return _kirim(dm.handle(data["pesan"], state), state)


@app.route("/api/reset", methods=["POST"])
def reset():
    state = _state()
    return _kirim(dm.reset(state), state)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.errorhandler(404)
def _404(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Endpoint tidak ditemukan.", "kode": "tidak_ditemukan"}), 404
    return e


@app.errorhandler(405)
def _405(e):
    return jsonify({"error": "Metode tidak diizinkan.", "kode": "metode_tidak_diizinkan"}), 405


@app.errorhandler(413)
def _413(e):
    return jsonify({"error": "Permintaan terlalu besar.", "kode": "terlalu_besar"}), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("FLASK_DEBUG") == "1")
