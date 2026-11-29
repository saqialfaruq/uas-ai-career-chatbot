import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chatbot.recommender import cosine, recommend


def test_cosine_identik_bernilai_satu():
    assert abs(cosine([1, 2, 3], [1, 2, 3]) - 1.0) < 1e-9


def test_cosine_tidak_peduli_skala():
    assert abs(cosine([1, 2, 3], [2, 4, 6]) - 1.0) < 1e-9


def test_jawaban_seragam_ditolak():
    assert recommend([3] * 8)["status"] == "jawaban_seragam"


def test_persona_desain_menghasilkan_uiux():
    hasil = recommend([2, 1, 5, 3, 4, 1, 1, 2])
    assert hasil["top"][0]["id"] == "uiux"
