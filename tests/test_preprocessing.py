import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chatbot.preprocessing import extract_careers, preprocess, preprocess_steps


def test_case_folding_dan_tanda_baca():
    assert preprocess("HALO!!!") == "halo"


def test_normalisasi_slang():
    assert "tidak" in preprocess("gak tau").split()


def test_stopword_dihapus_kata_tanya_dan_itu_dipertahankan():
    hasil = preprocess("apa itu data analyst dong").split()
    assert "apa" in hasil and "itu" in hasil and "dong" not in hasil


def test_frasa_front_end_menjadi_satu_token():
    assert "frontend" in preprocess("front end developer").split()


def test_masking_karier():
    assert preprocess("bedanya frontend sama backend", mask=True).count("karierx") == 2


def test_extract_careers_berurutan():
    assert extract_careers("mending ui/ux atau front end") == ["uiux", "frontend"]


def test_masukan_kosong_atau_bukan_string():
    assert preprocess("") == "" and preprocess("   ") == "" and preprocess(None) == ""


def test_steps_memuat_semua_tahap():
    s = preprocess_steps("Gimana cara belajar UI/UX?")
    for k in ["case_folding", "token", "normalisasi_slang", "tanpa_stopword", "stem", "hasil"]:
        assert k in s


def test_koreksi_typo_nama_karier():
    assert extract_careers("prospek frontnd developer") == ["frontend"]
    assert extract_careers("skill buat backnd apa") == ["backend"]
    koreksi = preprocess_steps("skill frontnd", mask=True)["koreksi_karier"]
    assert koreksi and koreksi[0][:2] == ("frontnd", "frontend")


def test_koreksi_nama_karier_tidak_menyentuh_kata_biasa():
    for kalimat in ["harga mobil bekas berapa", "berapa jarak jakarta ke bandung", "resep nasi goreng enak", "kapan konser berikutnya"]:
        assert extract_careers(kalimat) == []
