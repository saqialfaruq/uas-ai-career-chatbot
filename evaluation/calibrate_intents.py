"""Kalibrasi ambang intent TANPA memakai data uji.

Sumber kalibrasi:
 - Validasi leave-one-out (LOO) pada data latih: tiap contoh latih diprediksi oleh model yang dilatih
   tanpa contoh itu (mengukur kemampuan mengenali kalimat baru dari intent yang dikenal).
 - data/validation_set.json (kalimat di luar topik): mengukur kemampuan menolak (fallback).

Metrik gabungan J = laju_terima_benar(LOO) + laju_tolak(OOD) - laju_terima_salah(LOO).
Jalankan dari root project:  python -m evaluation.calibrate_intents
"""
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from chatbot import config
from chatbot.intent_classifier import IntentClassifier
from chatbot.knowledge_base import load_intents

CUTOFFS = [85, 90]
WEIGHTS = [0.3, 0.4, 0.5]
SATURASI = [1, 2]
THRESHOLDS = [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]
MARGINS = [0.0, 0.03, 0.05, 0.08, 0.10]


def main():
    intents = load_intents()["intents"]
    examples = [(it["tag"], s) for it in intents for s in it["contoh_kalimat"]]
    with open(ROOT / "data" / "validation_set.json", encoding="utf-8") as f:
        ood = json.load(f)["di_luar_topik"]

    # Latih sekali per contoh (LOO), simpan model
    loo_models = [IntentClassifier(threshold=0, margin=0).fit(intents, exclude_example=ex) for ex in examples]
    full = IntentClassifier(threshold=0, margin=0).fit(intents)

    hasil = []
    for cutoff, w, sat in itertools.product(CUTOFFS, WEIGHTS, SATURASI):
        config.FUZZY_CUTOFF = cutoff
        config.KEYWORD_SATURATION = sat
        loo, ood_s = [], []
        for (tag, text), m in zip(examples, loo_models):
            m.keyword_weight = w
            r = m.predict(text)
            top = r["top"]
            loo.append((tag, top[0]["tag"], top[0]["skor"], top[0]["skor"] - (top[1]["skor"] if len(top) > 1 else 0)))
        full.keyword_weight = w
        for t in ood:
            r = full.predict(t)
            ood_s.append(r["top"][0]["skor"] if r["top"] else 0.0)
        for T, M in itertools.product(THRESHOLDS, MARGINS):
            benar = sum(1 for tg, pr, sk, mg in loo if pr == tg and sk >= T and mg >= M) / len(loo)
            salah = sum(1 for tg, pr, sk, mg in loo if pr != tg and sk >= T and mg >= M) / len(loo)
            tolak = sum(1 for s in ood_s if s < T) / len(ood_s)
            hasil.append((benar + tolak - salah, cutoff, w, sat, T, M, benar, salah, tolak))
    hasil.sort(reverse=True)
    print("Top 10 kombinasi (J, fuzzy_cutoff, kw_weight, kw_saturasi, ambang, margin | terima_benar, terima_salah, tolak_OOD)")
    for h in hasil[:10]:
        print("J=%.3f cutoff=%d w=%.1f sat=%d T=%.2f M=%.2f | benar=%.3f salah=%.3f tolakOOD=%.3f" % h)
    best = hasil[0]
    print("\nREKOMENDASI: FUZZY_CUTOFF=%d KEYWORD_WEIGHT=%.1f KEYWORD_SATURATION=%d INTENT_THRESHOLD=%.2f AMBIGUITY_MARGIN_INTENT=%.2f" % best[1:6])
    print("Jumlah contoh LOO: %d | kalimat OOD validasi: %d" % (len(examples), len(ood)))


if __name__ == "__main__":
    main()
