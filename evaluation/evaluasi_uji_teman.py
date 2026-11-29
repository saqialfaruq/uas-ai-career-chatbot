"""Evaluasi chatbot pada data uji dari teman (independen), tanpa menyetel apa pun.

  python -m evaluation.impor_uji_teman              # impor balasan teman
  python -m evaluation.evaluasi_uji_teman           # evaluasi; tulis docs/hasil_uji_teman.md
  python -m evaluation.evaluasi_uji_teman --demo    # uji alur dengan data DEMO sintetis (tidak menulis berkas)
  python -m evaluation.evaluasi_uji_teman --buka-tersegel   # tampilkan detail kesalahan set tersegel (hanya setelah perbaikan selesai)

Aturan integritas: set tersegel (C) hanya dilaporkan agregatnya; detail kesalahan dan kata di luar
kosakata sengaja disembunyikan agar tidak ikut memengaruhi perbaikan. Jangan menyetel ambang, kamus,
atau contoh latih berdasarkan set tersegel.
"""
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sklearn.metrics import classification_report, confusion_matrix

from chatbot import config
from chatbot.intent_classifier import IntentClassifier
from chatbot.preprocessing import MASK_TOKEN, preprocess_steps
from evaluation.impor_uji_teman import DIR, impor, muat_kartu

BASELINE_TIDAK_INDEPENDEN = (44, 52)


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def hitung(sampel, kartu):
    clf = IntentClassifier().fit()
    surface = set(clf.surface_vocab)
    baris = []
    for s in sampel:
        k = kartu[s["kode"]]
        r = clf.predict(s["teks"])
        pred = r["intent"] if r["status"] == "ok" else r["status"]
        steps = preprocess_steps(s["teks"], mask=True)
        oov = [t for t in steps["tanpa_stopword"] if t not in surface and t != MASK_TOKEN]
        baris.append({**s, "diharapkan": k["intent"], "karier_diharapkan": k["karier"], "prediksi": pred,
                      "karier": r["karier"], "skor": r["top"][0]["skor"] if r["top"] else 0.0,
                      "status": r["status"], "koreksi": [c[:2] for c in (r["koreksi"] + steps["koreksi_karier"])],
                      "oov": oov, "benar": pred == k["intent"],
                      "entitas_benar": (set(r["karier"]) == set(k["karier"])) if k["karier"] else None})
    return baris


def rp(x):
    return ("%.1f%%" % (100 * x)).replace(".", ",")


def laporan(baris, tersegel, buka_tersegel=False, demo=False):
    n = len(baris)
    ok = sum(b["benar"] for b in baris)
    lo, hi = wilson(ok, n)
    L = ["# Hasil uji dari teman (data uji independen)\n"]
    if demo:
        L.append("> **DEMO SINTETIS: bukan hasil sebenarnya.** Data ditulis oleh pembuat sistem untuk menguji alur.\n")
    L.append("Tanggal: %s | Jumlah kalimat: %d | Penulis: %d | Set: %s | Set tersegel: %s\n" % (
        date.today().isoformat(), n, len({b["penulis"] for b in baris}), ", ".join(sorted({b["set"] for b in baris})), tersegel))
    L.append("Konfigurasi saat uji: ambang intent %.2f, margin %.2f, bobot keyword %.2f, cutoff fuzzy kata %d, cutoff fuzzy stem %d. Tidak ada penyetelan memakai data ini.\n" % (
        config.INTENT_THRESHOLD, config.AMBIGUITY_MARGIN_INTENT, config.KEYWORD_WEIGHT, config.FUZZY_CUTOFF, config.FUZZY_CUTOFF_STEM))
    L.append("## Ringkasan\n")
    L.append("- **Accuracy intent: %d/%d = %s** (interval kepercayaan Wilson 95%%: %s sampai %s)" % (ok, n, rp(ok / n), rp(lo), rp(hi)))
    ent = [b for b in baris if b["entitas_benar"] is not None]
    if ent:
        e_ok = sum(b["entitas_benar"] for b in ent)
        L.append("- Deteksi karier yang disebut: %d/%d = %s" % (e_ok, len(ent), rp(e_ok / len(ent))))
    L.append("- Pembanding (tidak independen, data uji lama): %d/%d = %s" % (BASELINE_TIDAK_INDEPENDEN[0], BASELINE_TIDAK_INDEPENDEN[1], rp(BASELINE_TIDAK_INDEPENDEN[0] / BASELINE_TIDAK_INDEPENDEN[1])))
    st = Counter(b["status"] for b in baris)
    L.append("- Keputusan bot: diterima %d, fallback %d, klarifikasi %d" % (st["ok"], st["fallback"], st["klarifikasi"]))
    kor = [b for b in baris if b["koreksi"]]
    L.append("- Kalimat yang terkena koreksi typo: %d (benar setelah koreksi: %d)" % (len(kor), sum(b["benar"] for b in kor)))
    L.append("\n## Accuracy per set\n")
    per = defaultdict(lambda: [0, 0])
    for b in baris:
        per[b["set"]][0] += b["benar"]; per[b["set"]][1] += 1
    for s in sorted(per):
        L.append("- Set %s%s: %d/%d = %s" % (s, " (tersegel)" if s == tersegel else "", per[s][0], per[s][1], rp(per[s][0] / per[s][1])))
    L.append("\n## Accuracy per penulis\n")
    pp = defaultdict(lambda: [0, 0])
    for b in baris:
        pp[b["penulis"]][0] += b["benar"]; pp[b["penulis"]][1] += 1
    for p in sorted(pp):
        L.append("- %s: %d/%d = %s" % (p, pp[p][0], pp[p][1], rp(pp[p][0] / pp[p][1])))
    y, p_ = [b["diharapkan"] for b in baris], [b["prediksi"] for b in baris]
    labels = sorted(set(y) | set(p_))
    L.append("\n## Precision, recall, F1 per kelas\n```\n%s```" % classification_report(y, p_, labels=labels, zero_division=0))
    cm = confusion_matrix(y, p_, labels=labels)
    L.append("\n## Confusion matrix (baris = diharapkan, kolom = prediksi)\n")
    L.append("| diharapkan \\ prediksi | " + " | ".join(labels) + " |")
    L.append("|---|" + "---|" * len(labels))
    for lab, row in zip(labels, cm):
        L.append("| %s | %s |" % (lab, " | ".join(str(x) for x in row)))

    terbuka = [b for b in baris if b["set"] != tersegel or buka_tersegel]
    sembunyi = [b for b in baris if b not in terbuka]
    oov = Counter(t for b in terbuka for t in b["oov"])
    L.append("\n## Kata di luar kosakata latih (sebelum koreksi)\n")
    L.append("Kalimat dengan minimal satu kata tak dikenal: %d dari %d (set terbuka). Kata paling sering: %s" % (
        sum(1 for b in terbuka if b["oov"]), len(terbuka), ", ".join("%s (%d)" % (t, c) for t, c in oov.most_common(15)) or "-"))
    L.append("\n## Daftar kesalahan\n")
    for b in terbuka:
        if not b["benar"]:
            L.append("- [%s %s] %r diharapkan=%s prediksi=%s (skor %.2f)%s" % (b["penulis"], b["kode"], b["teks"], b["diharapkan"], b["prediksi"], b["skor"],
                     (" koreksi=%s" % b["koreksi"]) if b["koreksi"] else ""))
    if sembunyi:
        L.append("\nSet tersegel: %d kesalahan dari %d kalimat; detail disembunyikan (gunakan --buka-tersegel hanya setelah perbaikan selesai)." % (
            sum(1 for b in sembunyi if not b["benar"]), len(sembunyi)))
    L.append("\n## Cara membaca\n- Sampel kecil: perhatikan interval kepercayaan, bukan hanya angka tunggal.\n- Penulis kalimat bukan pembuat sistem, tetapi kartu situasi ditulis pembuat sistem, sehingga cakupan topik tetap terbatas pada 15 jenis maksud.\n- Jangan menyetel sistem berdasarkan set tersegel; bila sistem diperbaiki berdasarkan set terbuka, laporkan sebelum dan sesudah, dan nilai akhir memakai set tersegel yang belum pernah dilihat kesalahannya.")
    return "\n".join(L) + "\n"


def main():
    demo, buka = "--demo" in sys.argv, "--buka-tersegel" in sys.argv
    meta, kartu = muat_kartu()
    if demo:
        sampel, peringatan = impor(DIR / "contoh_demo", kartu)
        for w in peringatan:
            print("PERINGATAN:", w)
    else:
        berkas = DIR / "jawaban_teman.json"
        if not berkas.exists():
            print("Belum ada data. Jalankan: python -m evaluation.impor_uji_teman (setelah menaruh balasan teman di data/uji_teman/masuk/).")
            return
        sampel = json.loads(berkas.read_text(encoding="utf-8"))["sampel"]
    if not sampel:
        print("Data kosong.")
        return
    teks = laporan(hitung(sampel, kartu), meta["set_tersegel"], buka, demo)
    print(teks)
    if not demo:
        (ROOT / "docs" / "hasil_uji_teman.md").write_text(teks, encoding="utf-8")
        print("Ditulis ke docs/hasil_uji_teman.md")


if __name__ == "__main__":
    main()
