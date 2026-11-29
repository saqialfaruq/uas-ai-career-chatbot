import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app as webapp


@pytest.fixture()
def client():
    webapp.app.config["TESTING"] = True
    return webapp.app.test_client()


def test_halaman_utama_memuat_elemen_kunci(client):
    html = client.get("/").get_data(as_text=True)
    for kunci in ["Karier IT mana yang cocok untukmu?", 'id="composer-input"', 'id="radar"', "Cara bot berpikir", "Petunjuk"]:
        assert kunci in html


def test_header_keamanan(client):
    r = client.get("/")
    assert "script-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Content-Type-Options"] == "nosniff"


def test_info_dan_health(client):
    info = client.get("/api/info").json
    assert info["jumlah_pertanyaan"] == 8 and len(info["karier"]) == 10 and len(info["atribut"]) == 8
    assert client.get("/api/health").json == {"status": "ok"}


def test_chat_dan_progress(client):
    r = client.post("/api/chat", json={"pesan": "mulai konsultasi"})
    assert r.status_code == 200 and r.json["progress"]["langkah"] == 1 and r.json["progress"]["total"] == 8
    r = client.post("/api/chat", json={"pesan": "4"})
    assert r.json["progress"]["langkah"] == 2


def test_urutan_peringkat_terjaga(client):
    client.post("/api/chat", json={"pesan": "mulai konsultasi"})
    for v in [2, 1, 5, 3, 4, 1, 1, 2]:
        client.post("/api/chat", json={"pesan": str(v)})
    r = client.post("/api/chat", json={"pesan": "lewati"}).json
    ids = [t["id"] for t in r["penjelasan"]["top"]]
    assert ids[0] == "uiux" and list(r["penjelasan"]["profil_karier"]) == ids
    assert r["kartu"]["jenis"] == "rekomendasi" and r["kartu"]["items"][0]["rank"] == 1


def test_perbandingan_memuat_kartu(client):
    r = client.post("/api/chat", json={"pesan": "bedanya frontend sama backend"}).json
    assert r["kartu"]["jenis"] == "perbandingan" and [r["kartu"]["a"]["id"], r["kartu"]["b"]["id"]] == ["frontend", "backend"]


def test_pesan_tidak_valid_ditolak(client):
    for body in [{"pesan": 5}, {"salah": "x"}, [], None]:
        r = client.post("/api/chat", json=body) if body is not None else client.post("/api/chat", data="bukan json", content_type="text/plain")
        assert r.status_code == 400 and r.json["kode"] == "pesan_tidak_valid"


def test_validasi_pesan_kosong_tetap_200(client):
    r = client.post("/api/chat", json={"pesan": "   "})
    assert r.status_code == 200 and r.json["penjelasan"]["validasi"] == "gagal"


def test_reset_dan_sesi_terpisah():
    a, b = webapp.app.test_client(), webapp.app.test_client()
    a.post("/api/chat", json={"pesan": "mulai konsultasi"})
    assert b.post("/api/chat", json={"pesan": "skill backend"}).json["mode"] == "bebas"
    assert a.post("/api/reset").json["mode"] == "bebas"
    assert a.post("/api/chat", json={"pesan": "4"}).json["mode"] == "bebas"   # sesi sudah direset, '4' bukan jawaban konsultasi


def test_endpoint_tidak_ada_dan_metode_salah(client):
    assert client.get("/api/tidak-ada").status_code == 404
    assert client.get("/api/chat").status_code == 405
