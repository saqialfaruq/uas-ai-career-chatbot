"""Mengukur dampak perubahan pencocokan fuzzy: sebelum dan sesudah.

  python -m evaluation.ukur_fuzzy --simpan sebelum     # rekam kondisi saat ini
  python -m evaluation.ukur_fuzzy --simpan sesudah     # setelah perubahan kode
  python -m evaluation.ukur_fuzzy --bandingkan         # tulis docs/perbaikan_fuzzy_tabel.md

Yang diukur: uji typo tambahan (data/uji_typo.json), validasi leave-one-out (LOO) data latih,
penolakan kalimat di luar topik (data/validation_set.json), accuracy data uji intent (TIDAK
independen), dan hasil seluruh skenario uji (evaluation/skenario_uji.json).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from chatbot import config
from chatbot.intent_classifier import IntentClassifier
from chatbot.knowledge_base import load_intents, load_test_set
from evaluation.run_scenarios import jalankan


def ukur():
    clf = IntentClassifier().fit()
    probe = json.load(open(ROOT / "data" / "uji_typo.json", encoding="utf-8"))["sampel"]
    rinci, per = [], defaultdict(lambda: [0, 0])
    for p in probe:
        r = clf.predict(p["teks"])
        ok_i = (r["status"] == "fallback") if p["diharapkan"] == "fallback" else (r["status"] == "ok" and r["intent"] == p["diharapkan"])
        ok_e = r["karier"] == p["karier"]
        ok = ok_i and ok_e
        rinci.append({"teks": p["teks"], "jenis": p["jenis"], "diharapkan": p["diharapkan"], "karier_diharapkan": p["karier"],
                      "status": r["status"], "intent": r["intent"], "karier": r["karier"],
                      "skor": r["top"][0]["skor"] if r["top"] else 0.0, "benar_intent": ok_i, "benar_entitas": ok_e, "benar": ok}) 
        per[p["jenis"]][0] += ok
        per[p["jenis"]][1] += 1

    intents = load_intents()["intents"]
    ex = [(it["tag"], s) for it in intents for s in it["contoh_kalimat"]]
    top1 = acc = salah = 0
    for tag, s in ex:
        r = IntentClassifier().fit(intents, exclude_example=(tag, s)).predict(s)
        top1 += r["top"][0]["tag"] == tag
        acc += (r["status"] == "ok" and r["intent"] == tag)
        salah += (r["status"] == "ok" and r["intent"] != tag)
    n = len(ex)

    ood = json.load(open(ROOT / "data" / "validation_set.json", encoding="utf-8"))["di_luar_topik"]
    lolos = [t for t in ood if clf.predict(t)["status"] == "ok"]

    uji = load_test_set()
    benar = 0
    for d in uji:
        r = clf.predict(d["teks"])
        benar += d["diharapkan"] == (r["intent"] if r["status"] == "ok" else r["status"])

    sken = {b["id"]: {"status": b["status"], "aktual": b["aktual"]} for b in jalankan()}
    return {
        "konfigurasi": {k: getattr(config, k) for k in dir(config) if k.startswith("FUZZY")},
        "uji_typo": {"rinci": rinci, "per_jenis": {k: v for k, v in per.items()}, "total": [sum(r["benar"] for r in rinci), len(rinci)]},
        "loo": {"n": n, "top1": top1 / n, "diterima_benar": acc / n, "diterima_salah": salah / n},
        "ood_validasi": {"ditolak": len(ood) - len(lolos), "total": len(ood), "lolos": lolos},
        "uji_intent_tidak_independen": {"benar": benar, "total": len(uji)},
        "skenario": sken,
    }


def bandingkan():
    a = json.load(open(ROOT / "evaluation" / "hasil_fuzzy_sebelum.json", encoding="utf-8"))
    b = json.load(open(ROOT / "evaluation" / "hasil_fuzzy_sesudah.json", encoding="utf-8"))
    pct = lambda x: ("%.1f%%" % (100 * x)).replace(".", ",")
    L = ["## Ringkasan metrik sebelum dan sesudah\n", "| Metrik | Sebelum | Sesudah |", "|---|---|---|"]
    ta, tb = a["uji_typo"]["total"], b["uji_typo"]["total"]
    L.append("| Uji typo tambahan, benar (intent dan karier) | %d/%d | %d/%d |" % (ta[0], ta[1], tb[0], tb[1]))
    for jenis in a["uji_typo"]["per_jenis"]:
        x, y = a["uji_typo"]["per_jenis"][jenis], b["uji_typo"]["per_jenis"][jenis]
        L.append("| - %s | %d/%d | %d/%d |" % (jenis, x[0], x[1], y[0], y[1]))
    L.append("| Validasi LOO: top-1 | %s | %s |" % (pct(a["loo"]["top1"]), pct(b["loo"]["top1"])))
    L.append("| Validasi LOO: diterima benar | %s | %s |" % (pct(a["loo"]["diterima_benar"]), pct(b["loo"]["diterima_benar"])))
    L.append("| Validasi LOO: diterima salah | %s | %s |" % (pct(a["loo"]["diterima_salah"]), pct(b["loo"]["diterima_salah"])))
    L.append("| Kalimat di luar topik ditolak (validasi) | %d/%d | %d/%d |" % (a["ood_validasi"]["ditolak"], a["ood_validasi"]["total"], b["ood_validasi"]["ditolak"], b["ood_validasi"]["total"]))
    L.append("| Data uji intent (tidak independen) | %d/%d | %d/%d |" % (a["uji_intent_tidak_independen"]["benar"], a["uji_intent_tidak_independen"]["total"], b["uji_intent_tidak_independen"]["benar"], b["uji_intent_tidak_independen"]["total"]))
    sa = sum(v["status"] == "SESUAI" for v in a["skenario"].values()); sb = sum(v["status"] == "SESUAI" for v in b["skenario"].values())
    L.append("| Skenario uji sesuai | %d/%d | %d/%d |" % (sa, len(a["skenario"]), sb, len(b["skenario"])))
    L.append("\n## Skenario yang berubah status\n")
    L += ["| ID | Sebelum | Sesudah |", "|---|---|---|"]
    for k in a["skenario"]:
        if a["skenario"][k]["status"] != b["skenario"][k]["status"]:
            L.append("| %s | %s | %s |" % (k, a["skenario"][k]["status"], b["skenario"][k]["status"]))
    L.append("\n## Rincian uji typo tambahan (kalimat per kalimat)\n")
    L += ["| Kalimat | Jenis | Diharapkan | Sebelum | Sesudah |", "|---|---|---|---|---|"]
    fmt = lambda r: ("benar" if r["benar"] else "salah") + " (%s; %s)" % (r["intent"] or r["status"], ",".join(r["karier"]) or "-")
    for x, y in zip(a["uji_typo"]["rinci"], b["uji_typo"]["rinci"]):
        L.append("| %s | %s | %s %s | %s | %s |" % (x["teks"], x["jenis"], x["diharapkan"], ",".join(x["karier_diharapkan"]) or "-", fmt(x), fmt(y)))
    (ROOT / "docs" / "perbaikan_fuzzy_tabel.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    if "--simpan" in sys.argv:
        nama = sys.argv[sys.argv.index("--simpan") + 1]
        hasil = ukur()
        (ROOT / "evaluation" / ("hasil_fuzzy_%s.json" % nama)).write_text(json.dumps(hasil, ensure_ascii=False, indent=2), encoding="utf-8")
        print("Tersimpan:", nama, "| konfigurasi:", hasil["konfigurasi"])
        print("Uji typo: %d/%d | per jenis: %s" % (hasil["uji_typo"]["total"][0], hasil["uji_typo"]["total"][1], hasil["uji_typo"]["per_jenis"]))
        print("LOO top1 %.3f benar %.3f salah %.3f | OOD ditolak %d/%d | uji intent %d/%d | skenario sesuai %d/%d" % (
            hasil["loo"]["top1"], hasil["loo"]["diterima_benar"], hasil["loo"]["diterima_salah"], hasil["ood_validasi"]["ditolak"], hasil["ood_validasi"]["total"],
            hasil["uji_intent_tidak_independen"]["benar"], hasil["uji_intent_tidak_independen"]["total"],
            sum(v["status"] == "SESUAI" for v in hasil["skenario"].values()), len(hasil["skenario"])))
    elif "--bandingkan" in sys.argv:
        bandingkan()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
