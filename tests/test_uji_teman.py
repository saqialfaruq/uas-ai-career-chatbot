import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chatbot.knowledge_base import load_intents
from evaluation.evaluasi_uji_teman import hitung, laporan, wilson
from evaluation.impor_uji_teman import DIR, impor, muat_kartu


def test_kunci_lengkap_dan_seimbang():
    meta, kartu = muat_kartu()
    assert len(kartu) == 45 and meta["set_tersegel"] == "C"
    tag = {i["tag"] for i in load_intents()["intents"]} | {"fallback"}
    for s in "ABC":
        intents = [k["intent"] for k in kartu.values() if k["set"] == s]
        assert len(intents) == 15 and set(intents) == tag      # tiap set mencakup 14 intent + fallback


def test_pesan_untuk_teman_tidak_membocorkan_label_atau_data_latih():
    meta, kartu = muat_kartu()
    tag = {i["tag"] for i in load_intents()["intents"]} | {"fallback", "klarifikasi"}
    latih = {s.lower() for i in load_intents()["intents"] for s in i["contoh_kalimat"]}
    for s in "ABC":
        pesan = (DIR / ("pesan_set_%s.txt" % s)).read_text(encoding="utf-8")
        for t in tag:
            if "_" in t or t in ("fallback", "klarifikasi"):      # kata biasa seperti 'sertifikasi' boleh muncul pada situasi
                assert t not in pesan
        assert "kunci" not in pesan.lower() and "label" not in pesan.lower()
        for k in (c for c in kartu if c[0] == s):
            assert k + "." in pesan
        assert not any(l in pesan.lower() for l in latih if len(l) > 12)


def test_impor_format_beragam(tmp_path):
    _, kartu = muat_kartu()
    (tmp_path / "ani_A.txt").write_text(
        "# komentar\n[10.20, 9/11/2026] Ani: A1: haloo\n a2 - bot ini bisa apa\nA3. tolong carikan karier\nA3: ganda\nA99: kode asing\nA4:\nbaris acak\n", encoding="utf-8")
    sampel, peringatan = impor(tmp_path, kartu)
    assert [s["kode"] for s in sampel] == ["A1", "A2", "A3"]
    assert sampel[0]["teks"] == "haloo" and sampel[0]["penulis"] == "ani"
    teks = " ".join(peringatan)
    for kunci in ["ganda", "tidak ada di kunci", "kosong", "tidak dikenali", "kurang"]:
        assert kunci in teks


def test_evaluasi_demo_berjalan_dan_tidak_menulis_hasil():
    meta, kartu = muat_kartu()
    sampel, _ = impor(DIR / "contoh_demo", kartu)
    assert len(sampel) == 15
    baris = hitung(sampel, kartu)
    teks = laporan(baris, meta["set_tersegel"], demo=True)
    assert "DEMO SINTETIS" in teks and "Accuracy intent" in teks
    assert 0 <= sum(b["benar"] for b in baris) <= 15


def test_laporan_menyembunyikan_detail_set_tersegel():
    meta, kartu = muat_kartu()
    sampel = [{"penulis": "x", "set": "C", "kode": "C15", "teks": "kalimat rahasia tersegel xyz"},
              {"penulis": "x", "set": "A", "kode": "A15", "teks": "kalimat terbuka abc"}]
    baris = hitung(sampel, kartu)
    for b in baris:
        b["benar"], b["prediksi"] = False, "salah_sengaja"
    tertutup = laporan(baris, "C", buka_tersegel=False)
    assert "rahasia tersegel" not in tertutup and "kalimat terbuka" in tertutup and "detail disembunyikan" in tertutup
    assert "rahasia tersegel" in laporan(baris, "C", buka_tersegel=True)


def test_interval_wilson():
    lo, hi = wilson(45, 50)
    assert 0.78 < lo < 0.80 and 0.94 < hi < 0.96
    assert wilson(0, 0) == (0.0, 0.0)
