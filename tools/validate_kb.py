"""Validasi konsistensi knowledge base. Jalankan sebelum commit/pengujian:
    python tools/validate_kb.py
Keluar dengan kode 1 bila ada error.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chatbot.knowledge_base import (load_careers, load_differentiators, load_intents,
                                    load_keyword_map, load_questions, load_test_set)

errors, warnings = [], []


def err(m):
    errors.append(m)


def warn(m):
    warnings.append(m)


urutan, careers = load_careers()
ids = [c["id"] for c in careers]
if len(set(ids)) != len(ids):
    err("ID karier tidak unik")
if len(careers) != 10:
    warn("Jumlah karier %d (rencana: 10)" % len(careers))

for c in careers:
    if set(c["atribut"]) != set(urutan):
        err("Atribut %s tidak lengkap" % c["id"])
    for a, v in c["atribut"].items():
        if not (isinstance(v, int) and 0 <= v <= 5):
            err("Skor %s.%s di luar 0-5: %r" % (c["id"], a, v))
    if not c["sumber"]:
        warn("Karier %s: field 'sumber' masih kosong" % c["id"])
    if c["status_verifikasi"] != "terverifikasi":
        warn("Karier %s: status %s" % (c["id"], c["status_verifikasi"]))

aliases = {}
for c in careers:
    for al in c["alias"]:
        if al in aliases and aliases[al] != c["id"]:
            warn("Alias '%s' dipakai oleh %s dan %s" % (al, aliases[al], c["id"]))
        aliases[al] = c["id"]

intents = load_intents()["intents"]
tags = [i["tag"] for i in intents]
if len(set(tags)) != len(tags):
    err("Tag intent tidak unik")
if len(intents) < 10:
    err("Intent kurang dari 10 (syarat minimum kategori D)")
train = set()
for i in intents:
    n = len(i["contoh_kalimat"])
    if n < 8:
        warn("Intent %s hanya %d contoh (target 8-15)" % (i["tag"], n))
    for k in i["contoh_kalimat"]:
        train.add(k.strip().lower())

tests = load_test_set()
valid_labels = set(tags) | {"fallback", "klarifikasi"}
for t in tests:
    if t["diharapkan"] not in valid_labels:
        err("Label uji tidak dikenal: %s" % t["diharapkan"])
    if t["teks"].strip().lower() in train:
        err("Kalimat uji bocor dari data latih: %r" % t["teks"])
if len(tests) < 60:
    warn("Data uji %d kalimat (target akhir 60-100)" % len(tests))

q = load_questions()["pertanyaan"]
if [x["atribut"] for x in q] != urutan:
    err("Urutan atribut pada questions.json berbeda dengan careers.json")

km = load_keyword_map()
if set(km) != set(urutan):
    err("keyword_attribute_map.json tidak memuat semua atribut")

for p in load_differentiators():
    for k in p["karier"]:
        if k not in ids:
            err("differentiators.json: karier tidak dikenal %s" % k)
    for o in p["opsi"]:
        if o["pilih"] not in p["karier"]:
            err("differentiators.json: opsi memilih karier di luar pasangan: %s" % o["pilih"])

print("Karier: %d | Intent: %d (contoh latih: %d) | Data uji: %d"
      % (len(careers), len(intents), len(train), len(tests)))
for w in warnings:
    print("PERINGATAN:", w)
for e in errors:
    print("ERROR:", e)
print("\n%d error, %d peringatan" % (len(errors), len(warnings)))
sys.exit(1 if errors else 0)
