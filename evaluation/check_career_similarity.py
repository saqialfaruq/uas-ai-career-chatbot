"""Cek kemiripan antar vektor karier. Pasangan dengan cosine tinggi sulit dibedakan
bot dan sebaiknya punya pertanyaan pembeda (data/differentiators.json).

Jalankan dari root project:  python -m evaluation.check_career_similarity
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chatbot.knowledge_base import load_careers, load_differentiators
from chatbot.recommender import cosine

AMBANG = 0.95


def main():
    urutan, careers = load_careers()
    vec = {c["id"]: [c["atribut"][a] for a in urutan] for c in careers}
    covered = {"|".join(sorted(p["karier"])) for p in load_differentiators()}
    pairs = sorted(((cosine(vec[a], vec[b]), a, b)
                    for a, b in itertools.combinations(vec, 2)), reverse=True)
    print("Pasangan karier dengan cosine >= %.2f:" % AMBANG)
    for s, a, b in pairs:
        if s >= AMBANG:
            k = "|".join(sorted([a, b]))
            print("  %.3f  %-22s %-22s %s" % (s, a, b,
                  "(ada pertanyaan pembeda)" if k in covered else "(BELUM ada pembeda)"))
    print("\nPasangan dengan pembeda tetapi cosine < %.2f (cek apakah masih perlu):" % AMBANG)
    for s, a, b in pairs:
        k = "|".join(sorted([a, b]))
        if k in covered and s < AMBANG:
            print("  %.3f  %s vs %s" % (s, a, b))


if __name__ == "__main__":
    main()
