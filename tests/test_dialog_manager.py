import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chatbot.dialog_manager import DialogManager


@pytest.fixture(scope="module")
def dm():
    return DialogManager()


def kirim(dm, s, *pesan):
    r = None
    for p in pesan:
        r = dm.handle(p, s)
    return r


def test_sapaan(dm):
    s = dm.new_session()
    assert "asisten" in kirim(dm, s, "halo")["jawaban"].lower()


def test_intent_entitas_eksplisit(dm):
    s = dm.new_session()
    r = kirim(dm, s, "skill buat backend apa")
    assert "Backend Developer" in r["jawaban"] and "Struktur data" in r["jawaban"]


def test_slot_filling_karier_kosong(dm):
    s = dm.new_session()
    r1 = kirim(dm, s, "roadmap belajar")
    assert "Karier mana" in r1["jawaban"] or "karier yang mana" in r1["jawaban"].lower()
    r2 = kirim(dm, s, "frontend")
    assert "Roadmap belajar Frontend Developer" in r2["jawaban"]


def test_memori_konteks_follow_up(dm):
    s = dm.new_session()
    kirim(dm, s, "skill backend")
    r = kirim(dm, s, "kalau frontend?")
    assert "Frontend Developer" in r["jawaban"] and "Skill utama" in r["jawaban"]
    assert r["penjelasan"]["konteks_dipakai"] is True


def test_bandingkan_dua_karier(dm):
    s = dm.new_session()
    r = kirim(dm, s, "bedanya frontend sama backend")
    assert "Perbedaan atribut terbesar" in r["jawaban"]
    assert len(r["penjelasan"]["tabel_atribut"]) == 8


def test_validasi_pesan_kosong_dan_terlalu_panjang(dm):
    s = dm.new_session()
    assert "tidak boleh kosong" in kirim(dm, s, "   ")["jawaban"].lower()
    assert "terlalu panjang" in kirim(dm, s, "x" * 400)["jawaban"].lower()


def test_fallback_di_luar_topik(dm):
    s = dm.new_session()
    assert "belum mengerti" in kirim(dm, s, "resep nasi goreng enak")["jawaban"].lower()


def konsultasi(dm, jawaban, teks_bebas="lewati"):
    s = dm.new_session()
    kirim(dm, s, "mulai konsultasi")
    for j in jawaban:
        r = kirim(dm, s, str(j))
    assert s["mode"] == "teks_bebas"
    return s, kirim(dm, s, teks_bebas)


def test_konsultasi_persona_desain_menghasilkan_uiux(dm):
    s, r = konsultasi(dm, [2, 1, 5, 3, 4, 1, 1, 2])
    assert s["hasil"][0] == "uiux" and "UI/UX Designer" in r["jawaban"]


def test_konsultasi_pertanyaan_pembeda_lalu_hasil(dm):
    s, r = konsultasi(dm, [4, 1, 3, 3, 2, 1, 1, 2])
    assert s["mode"] == "pembeda"
    r = kirim(dm, s, "2")            # pilihan kedua pada pasangan frontend|mobile
    assert s["mode"] in ("pembeda", "bebas")
    if s["mode"] == "pembeda":       # bisa ada pasangan pembeda berikutnya
        r = kirim(dm, s, "2")
    assert s["mode"] == "bebas" and s["hasil"]


def test_jawaban_seragam_mengulang(dm):
    s, r = konsultasi(dm, [3] * 8)
    assert "hampir sama" in r["jawaban"] and s["mode"] == "konsultasi" and s["q_index"] == 0


def test_validasi_skala_dan_tidak_maju(dm):
    s = dm.new_session()
    kirim(dm, s, "mulai konsultasi")
    for salah in ["abc", "7", "0"]:
        r = kirim(dm, s, salah)
        assert s["q_index"] == 0 and "Pertanyaan 1" in r["jawaban"]
    kirim(dm, s, "4")
    assert s["q_index"] == 1 and s["jawaban"] == [4]


def test_reset_di_tengah_konsultasi(dm):
    s = dm.new_session()
    kirim(dm, s, "mulai konsultasi", "5", "4")
    r = kirim(dm, s, "ulang")
    assert s["mode"] == "bebas" and s["jawaban"] == [] and "direset" in r["jawaban"]


def test_teks_bebas_menambah_minat(dm):
    s, r = konsultasi(dm, [3, 3, 3, 4, 3, 3, 3, 3], "aku suka desain dan figma")
    assert s["boost"].get("visual", 0) >= 1


def test_tawaran_konsultasi_dijawab_ya(dm):
    s = dm.new_session()
    r = kirim(dm, s, "aku bingung mau ambil karier IT apa")
    assert s["tawarkan_konsultasi"] is True
    r = kirim(dm, s, "ya")
    assert s["mode"] == "konsultasi" and "Pertanyaan 1" in r["jawaban"]


def test_tawaran_konsultasi_tidak_menjebak(dm):
    s = dm.new_session()
    kirim(dm, s, "aku bingung mau ambil karier IT apa")
    r = kirim(dm, s, "skill backend")
    assert s["mode"] == "bebas" and "Backend Developer" in r["jawaban"]
