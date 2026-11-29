"""Mesin rekomendasi karier: cosine similarity antara vektor profil pengguna
dan vektor atribut tiap karier.

Penjelasan metode (untuk laporan):
- Pengguna dan karier sama-sama direpresentasikan sebagai vektor 8 dimensi.
- Kecocokan = cosine similarity: (u . c) / (|u| |c|). Nilai mendekati 1 berarti arah profil sama.
- Penjelasan hasil = kontribusi tiap atribut terhadap skor: (u_i * c_i) / (|u| |c|).
- Keterbatasan: cosine hanya membandingkan ARAH vektor, bukan besarnya. Maka jawaban seragam
  (semua 1 atau semua 3) menghasilkan skor identik; ditangani dengan penjaga simpangan baku
  (MIN_ANSWER_STD). Karier yang vektornya sangat mirip ditangani dengan pertanyaan pembeda.
"""
import math
from .config import (AMBIGUITY_MARGIN_CAREER, DIFFERENTIATOR_BONUS,
                     MIN_ANSWER_STD, TOP_K)
from .knowledge_base import load_careers, load_differentiators


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def std(values):
    m = sum(values) / len(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / len(values))


def _pair_key(a, b):
    return "|".join(sorted([a, b]))


def recommend(answers, pembeda=None):
    """answers: daftar 8 angka (1-5) sesuai urutan atribut.
    pembeda: dict {"id_a|id_b": "id_karier_dipilih"} (kunci diurutkan abjad).

    Mengembalikan dict dengan kunci:
      status: "ok" | "perlu_pembeda" | "jawaban_seragam"
      top: daftar (id, nama, skor, alasan) sebanyak TOP_K
      pertanyaan_pembeda: bila status == "perlu_pembeda"
    """
    pembeda = pembeda or {}
    urutan, careers = load_careers()
    if len(answers) != len(urutan):
        raise ValueError("Jumlah jawaban harus %d" % len(urutan))

    if std(answers) < MIN_ANSWER_STD:
        return {"status": "jawaban_seragam", "top": []}

    nu = math.sqrt(sum(x * x for x in answers))
    scored = []
    for c in careers:
        vec = [c["atribut"][a] for a in urutan]
        score = cosine(answers, vec)
        nc = math.sqrt(sum(x * x for x in vec))
        kontribusi = {a: (answers[i] * vec[i]) / (nu * nc) if nu and nc else 0.0
                      for i, a in enumerate(urutan)}
        alasan = sorted(kontribusi.items(), key=lambda kv: kv[1], reverse=True)[:3]
        scored.append({"id": c["id"], "nama": c["nama"], "skor": score,
                       "alasan": [a for a, _ in alasan]})

    # Terapkan bonus dari jawaban pertanyaan pembeda
    for s in scored:
        if s["id"] in pembeda.values():
            s["skor"] += DIFFERENTIATOR_BONUS

    scored.sort(key=lambda s: s["skor"], reverse=True)
    top = scored[:TOP_K]

    # Cek apakah perlu pertanyaan pembeda: semua kandidat yang selisihnya dari
    # peringkat 1 kurang dari AMBIGUITY_MARGIN_CAREER dianggap bersaing.
    kandidat = [s for s in scored if scored[0]["skor"] - s["skor"] < AMBIGUITY_MARGIN_CAREER]
    ids = [s["id"] for s in kandidat]
    if len(kandidat) >= 2:
        for p in load_differentiators():
            k = _pair_key(*p["karier"])
            if p["karier"][0] in ids and p["karier"][1] in ids and k not in pembeda:
                return {"status": "perlu_pembeda", "top": top, "kandidat": ids,
                        "pertanyaan_pembeda": p, "kunci_pasangan": k}

    return {"status": "ok", "top": top}
