# Asisten Konsultasi Karier IT (UAS Kecerdasan Buatan)

Chatbot konsultasi karier bidang Teknologi Informasi berbasis **intent recognition** (TF-IDF + cosine similarity)
dan **pencocokan profil minat-kompetensi** (cosine similarity vektor atribut). Prototipe akademik, bukan pengganti konselor karier.

- Mata kuliah: Kecerdasan Buatan, Universitas Pamulang (Kategori D: Chatbot / Virtual Assistant)
- Identitas: [Nama lengkap] | [NIM] | [Kelas] | [Dosen]
- Status: preprocessing, intent classifier, dialog manager, dan UI web (Flask) selesai; berikutnya pengujian skenario, data uji baru, dan laporan.

## Struktur proyek

```
app.py                      Aplikasi web Flask (API + halaman)
templates/index.html        Halaman utama
static/css/style.css        Tema biru soft
static/js/app.js            Logika UI (chat, radar, panel penjelasan)
chatbot/
  config.py                 Ambang batas dan konfigurasi
  knowledge_base.py         Pemuat data JSON
  preprocessing.py          Preprocessing teks + masking karier - sudah berfungsi
  intent_classifier.py      TF-IDF + cosine + keyword + fuzzy typo - sudah berfungsi
  dialog_manager.py         Alur dialog, konsultasi, konteks, slot filling - sudah berfungsi
  recommender.py            Rekomendasi karier (cosine profil) - sudah berfungsi
data/
  careers.json              10 karier: skor final atribut berbasis sumber (perlu review); skill/roadmap masih DRAF
  intents.json              14 intent + contoh kalimat latih + fallback
  questions.json            8 pertanyaan konsultasi + validasi input
  keyword_attribute_map.json  Kata kunci teks bebas -> atribut
  differentiators.json      Pertanyaan pembeda untuk karier yang mirip
  test_set.json             Data uji intent (terpisah dari data latih)
  validation_set.json       Kalimat di luar topik untuk kalibrasi ambang
  uji_typo.json             24 kalimat uji khusus typo dan singkatan
  uji_teman/                Paket data uji independen dari teman (pesan siap kirim, kunci, README protokol)
  preprocessing_resources.json  Kamus frasa, slang, stopword
evaluation/
  scenarios.json            Skenario persona untuk menguji rekomendasi
  evaluate_recommender.py   Jalankan skenario persona
  check_career_similarity.py  Cek kemiripan antar karier
  calibrate_intents.py      Kalibrasi ambang intent (LOO + validasi)
  evaluate_intents.py       Evaluasi intent pada data uji
  skenario_uji.json         19 skenario uji (harapan, cek, analisis)
  run_scenarios.py          Jalankan skenario, hasilkan tabel uji
  ukur_fuzzy.py             Ukur dampak perubahan fuzzy (sebelum/sesudah)
  impor_uji_teman.py        Impor balasan teman menjadi data uji
  evaluasi_uji_teman.py     Evaluasi pada data uji teman (set C tersegel)
tools/validate_kb.py        Validasi konsistensi knowledge base
tools/chat_cli.py           Coba chatbot di terminal (--explain, --demo)
tools/screenshots.py        Tangkapan layar UI otomatis (butuh playwright)
tests/                      Unit test (preprocessing, intent classifier, recommender)
docs/
  skor_worksheet.csv        Lembar kerja verifikasi skor atribut (80 baris)
  sources.md                Panduan dan catatan sumber
  ai_disclosure.md          Pernyataan penggunaan AI generatif
  design_notes.md           Catatan keputusan desain dan keterbatasan
  contoh_percakapan.md      Transkrip demo otomatis (4 skenario)
  tabel_skenario_uji.md/.csv  Tabel skenario uji untuk laporan Bab IV
  perbaikan_fuzzy.md        Laporan perbaikan fuzzy sebelum dan sesudah (Bab IV)
  arsip/                    Tabel skenario sebelum perbaikan fuzzy
  screenshots/              Tangkapan layar UI desktop dan mobile
```

## Menjalankan (saat ini)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    | Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python tools/validate_kb.py                    # cek data
python -m evaluation.check_career_similarity   # cek kemiripan karier
python -m evaluation.evaluate_recommender      # uji skenario persona
python -m evaluation.calibrate_intents         # kalibrasi ambang intent
python -m evaluation.evaluate_intents          # evaluasi intent (data uji)
python -m evaluation.run_scenarios             # tabel skenario uji (docs/tabel_skenario_uji.*)
python -m evaluation.ukur_fuzzy --simpan sesudah   # ukur ulang metrik fuzzy (lihat docstring)
python -m evaluation.impor_uji_teman           # impor balasan teman (lihat data/uji_teman/README.md)
python -m evaluation.evaluasi_uji_teman        # evaluasi independen -> docs/hasil_uji_teman.md
python -m pytest -q tests
python tools/chat_cli.py --explain             # coba chatbot di terminal
python app.py                                  # jalankan web, buka http://127.0.0.1:5000
```

Aplikasi web: `python app.py` lalu buka http://127.0.0.1:5000 (port bisa diubah dengan variabel `PORT`). Untuk tangkapan layar otomatis: `pip install playwright && python -m playwright install chromium`, jalankan server, lalu `python tools/screenshots.py`.

## Sumber data

Lihat `docs/sources.md`. Skor atribut sudah berbasis sumber (tingkat bukti beragam, lihat `tingkat_bukti_skor`); field skill, tools, roadmap, sertifikasi, dan prospek masih draf.

## Penggunaan AI generatif

Lihat `docs/ai_disclosure.md`.
