"""Jalankan skenario persona (evaluation/scenarios.json) ke mesin rekomendasi dan
tampilkan tabel: skenario, hasil diharapkan, hasil aktual, status, kesesuaian.

Aturan kesesuaian (tulis ulang di laporan):
- status "ok"             : sesuai bila karier teratas == diharapkan
- status "perlu_pembeda"  : sesuai bila diharapkan termasuk dalam kandidat yang bersaing (selisih skor kecil)
- status "jawaban_seragam": sesuai bila diharapkan == "klarifikasi"

Jalankan dari root project:  python -m evaluation.evaluate_recommender
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from chatbot.recommender import recommend


def main():
    with open(ROOT / "evaluation" / "scenarios.json", encoding="utf-8") as f:
        skenario = json.load(f)["skenario"]
    ok = 0
    print("| ID | Diharapkan | Aktual (top-3) | Status | Sesuai |")
    print("|---|---|---|---|---|")
    for s in skenario:
        hasil = recommend(s["jawaban"], s.get("pembeda"))
        top = ", ".join("%s (%.3f)" % (t["id"], t["skor"]) for t in hasil["top"]) or "-"
        if hasil["status"] == "ok":
            sesuai = hasil["top"][0]["id"] == s["diharapkan"]
        elif hasil["status"] == "perlu_pembeda":
            sesuai = s["diharapkan"] in hasil["kandidat"]
        else:
            sesuai = s["diharapkan"] == "klarifikasi"
        ok += sesuai
        print("| %s | %s | %s | %s | %s |" % (s["id"], s["diharapkan"], top,
              hasil["status"], "ya" if sesuai else "TIDAK"))
    print("\nSesuai: %d/%d" % (ok, len(skenario)))


if __name__ == "__main__":
    main()
