import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from evaluation.run_scenarios import jalankan


def test_skenario_uji_dan_analisisnya_tidak_basi():
    baris = jalankan()
    assert len(baris) >= 5                                   # syarat tugas: minimal 5 skenario
    for b in baris:
        assert b.get("analisis"), "skenario %s belum dianalisis" % b["id"]
        # status berubah sejak analisis ditulis -> analisis harus diperbarui
        assert b["status"] == b["status_saat_dianalisis"], "status %s berubah, perbarui analisisnya" % b["id"]
