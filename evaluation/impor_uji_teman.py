"""Mengimpor balasan teman (teks hasil salin dari WhatsApp/chat) menjadi data uji.

Letakkan balasan tiap teman sebagai berkas .txt di data/uji_teman/masuk/ dengan nama
<penulis>_<SET>.txt, misalnya teman1_A.txt. Format isi: satu baris per situasi, "KODE: kalimat"
(contoh: "A4: data analyst tuh kerjanya apa"). Awalan WhatsApp seperti "[10.20, 9/11/2026] Budi: "
dan huruf kecil pada kode ditoleransi. Baris yang diawali '#' diabaikan.

Jalankan dari root project:  python -m evaluation.impor_uji_teman
Keluaran: data/uji_teman/jawaban_teman.json
"""
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DIR = ROOT / "data" / "uji_teman"
AWALAN_WA = re.compile(r"^\s*\[[^\]]+\]\s*[^:]{0,40}:\s*")
BARIS = re.compile(r"^\s*([ABCabc])\s*(\d{1,2})\s*[:.\-)]\s*(.*?)\s*$")


def muat_kartu():
    with open(DIR / "kunci_label.json", encoding="utf-8") as f:
        data = json.load(f)
    return data["_meta"], {k["kode"]: k for k in data["kartu"]}


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def impor(direktori, kartu):
    """Mengembalikan (sampel, peringatan). Tidak menulis berkas."""
    from chatbot.knowledge_base import load_intents
    latih = {_norm(s) for it in load_intents()["intents"] for s in it["contoh_kalimat"]}
    sampel, peringatan = [], []
    for f in sorted(Path(direktori).glob("*.txt")):
        penulis = f.stem.split("_")[0]
        terlihat = set()
        for no, baris in enumerate(f.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not baris.strip() or baris.strip().startswith("#"):
                continue
            m = BARIS.match(AWALAN_WA.sub("", baris))
            if not m:
                peringatan.append("%s:%d baris tidak dikenali, dilewati: %r" % (f.name, no, baris[:60]))
                continue
            kode, teks = m.group(1).upper() + str(int(m.group(2))), m.group(3).strip()
            if kode not in kartu:
                peringatan.append("%s:%d kode %s tidak ada di kunci, dilewati" % (f.name, no, kode))
            elif not teks:
                peringatan.append("%s:%d %s kosong, dilewati" % (f.name, no, kode))
            elif kode in terlihat:
                peringatan.append("%s:%d %s ganda, memakai yang pertama" % (f.name, no, kode))
            else:
                terlihat.add(kode)
                if _norm(teks) in latih:
                    peringatan.append("%s:%d %s identik dengan contoh latih (tetap dipakai, tapi periksa apakah teman mencontek)" % (f.name, no, kode))
                sampel.append({"penulis": penulis, "set": kode[0], "kode": kode, "teks": teks})
        per_set = defaultdict(set)
        for k in terlihat:
            per_set[k[0]].add(k)
        for s, ada in per_set.items():
            hilang = sorted((c for c in kartu if c[0] == s and c not in ada), key=lambda c: int(c[1:]))
            if hilang:
                peringatan.append("%s: set %s kurang %d kartu: %s" % (f.name, s, len(hilang), ", ".join(hilang)))
    return sampel, peringatan


def main():
    meta, kartu = muat_kartu()
    sampel, peringatan = impor(DIR / "masuk", kartu)
    if not sampel:
        print("Belum ada balasan di data/uji_teman/masuk/. Kirim pesan_set_A/B/C.txt ke teman, simpan balasannya sebagai teman1_A.txt dst., lalu jalankan lagi.")
        return
    (DIR / "jawaban_teman.json").write_text(json.dumps({"_meta": {"diimpor": date.today().isoformat(), "jumlah": len(sampel)}, "sampel": sampel}, ensure_ascii=False, indent=2), encoding="utf-8")
    penulis = sorted({s["penulis"] for s in sampel})
    print("%d kalimat dari %d penulis (%s). Tersimpan di data/uji_teman/jawaban_teman.json" % (len(sampel), len(penulis), ", ".join(penulis)))
    for p in peringatan:
        print("PERINGATAN:", p)


if __name__ == "__main__":
    main()
