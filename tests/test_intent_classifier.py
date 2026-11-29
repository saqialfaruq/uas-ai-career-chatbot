import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chatbot.intent_classifier import IntentClassifier


@pytest.fixture(scope="module")
def clf():
    return IntentClassifier().fit()


def test_sapaan(clf):
    r = clf.predict("halo")
    assert r["status"] == "ok" and r["intent"] == "sapaan"


def test_typo_dikoreksi(clf):
    r = clf.predict("haloo bot")
    assert r["intent"] == "sapaan" and r["koreksi"]


def test_di_luar_topik_fallback(clf):
    assert clf.predict("resep nasi goreng enak")["status"] == "fallback"


def test_masukan_kosong_fallback(clf):
    assert clf.predict("   ")["status"] == "fallback"


def test_top_k_dan_penjelasan(clf):
    r = clf.predict("bedanya frontend sama backend apa")
    assert len(r["top"]) == 3
    for k in ["tag", "skor", "cosine", "keyword_skor", "keyword_cocok", "contoh_terdekat"]:
        assert k in r["top"][0]
    assert r["karier"] == ["frontend", "backend"]


def test_koreksi_typo_tingkat_kata_sebelum_stemming(clf):
    r = clf.predict("gmn caranya blajar ui ux dr nol")
    assert r["status"] == "ok" and r["intent"] == "roadmap_belajar" and r["karier"] == ["uiux"]
    assert ("blajar", "belajar") == tuple(r["koreksi"][0][:2]) and r["koreksi"][0][3] == "kata"


def test_kata_mirip_ejaan_tidak_salah_dikoreksi(clf):
    for kalimat in ["berapa jarak jakarta ke bandung", "harga mobil bekas berapa", "resep nasi goreng enak"]:
        r = clf.predict(kalimat)
        assert r["status"] == "fallback" and not r["koreksi"]
