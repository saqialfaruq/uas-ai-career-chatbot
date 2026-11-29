"""Evaluasi intent pada data uji (data/test_set.json): accuracy, precision/recall/F1 per kelas,
confusion matrix, rincian per jenis kalimat, dan daftar kesalahan.

Label prediksi: tag intent bila status 'ok'; 'fallback' atau 'klarifikasi' sesuai keputusan sistem.
PERINGATAN INTEGRITAS: jangan menyetel ambang/data latih berdasarkan kesalahan di sini.
Kalibrasi memakai evaluation/calibrate_intents.py (LOO + data validasi). Bila data uji sudah
dipakai untuk perbaikan, buat data uji baru agar evaluasi tetap jujur.

Jalankan dari root project:  python -m evaluation.evaluate_intents
"""
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sklearn.metrics import classification_report, confusion_matrix

from chatbot.intent_classifier import IntentClassifier
from chatbot.knowledge_base import load_test_set


def label(r):
    return r["intent"] if r["status"] == "ok" else r["status"]


def main():
    clf = IntentClassifier().fit()
    data = load_test_set()
    y_true, y_pred, rows = [], [], []
    for d in data:
        r = clf.predict(d["teks"])
        y_true.append(d["diharapkan"])
        y_pred.append(label(r))
        rows.append((d, r))
    acc = sum(a == b for a, b in zip(y_true, y_pred)) / len(y_true)
    labels = sorted(set(y_true) | set(y_pred))

    out = []
    out.append("# Hasil evaluasi intent (data uji)\n")
    out.append("Jumlah data uji: %d | Accuracy: %.3f\n" % (len(data), acc))
    out.append("> Catatan integritas: bila data uji ini sudah pernah dilihat kesalahannya dan model/keyword diperbaiki sesudahnya, angka ini TIDAK independen (optimistis). Gunakan data uji baru untuk klaim di laporan.\n")
    out.append("## Precision / recall / F1 per kelas\n```\n%s```\n" % classification_report(y_true, y_pred, labels=labels, zero_division=0))
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    out.append("## Confusion matrix (baris = diharapkan, kolom = prediksi)\n")
    out.append("| diharapkan \\ prediksi | " + " | ".join(labels) + " |")
    out.append("|---|" + "---|" * len(labels))
    for lab, row in zip(labels, cm):
        out.append("| %s | %s |" % (lab, " | ".join(str(x) for x in row)))
    per = defaultdict(lambda: [0, 0])
    for (d, _), p in zip(rows, y_pred):
        per[d["jenis"]][1] += 1
        per[d["jenis"]][0] += d["diharapkan"] == p
    out.append("\n## Accuracy per jenis kalimat\n")
    for k, (b, n) in sorted(per.items()):
        out.append("- %s: %d/%d (%.2f)" % (k, b, n, b / n))
    out.append("\n## Kesalahan\n")
    for (d, r), p in zip(rows, y_pred):
        if d["diharapkan"] != p:
            top = ", ".join("%s %.2f" % (x["tag"], x["skor"]) for x in r["top"])
            out.append("- [%s] %r diharapkan=%s prediksi=%s | top: %s" % (d["jenis"], d["teks"], d["diharapkan"], p, top))
    text = "\n".join(out)
    print(text)
    (ROOT / "evaluation" / "hasil_evaluasi_intent.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
