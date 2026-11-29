"""Konfigurasi dan ambang batas sistem.

Semua nilai di sini adalah NILAI AWAL (tentatif). Kalibrasi ulang setelah
pengujian (Minggu 3) dan catat alasan perubahannya di laporan.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# --- Intent recognition ---
INTENT_THRESHOLD = 0.30          # skor minimum agar intent diterima (di bawahnya -> fallback); hasil kalibrasi
AMBIGUITY_MARGIN_INTENT = 0.08   # selisih skor intent #1 dan #2 di bawah ini -> tanya klarifikasi; hasil kalibrasi

# --- Rekomendasi karier ---
TOP_K = 3
MIN_ANSWER_STD = 0.5             # simpangan baku jawaban di bawah ini dianggap seragam -> minta klarifikasi
AMBIGUITY_MARGIN_CAREER = 0.03   # selisih skor karier #1 dan #2 di bawah ini -> pertanyaan pembeda
DIFFERENTIATOR_BONUS = 0.05      # bonus skor untuk karier yang dipilih pada pertanyaan pembeda

# --- Validasi input ---
TEXT_MAX_LEN = 300

# --- Intent recognition: bobot dan fuzzy matching (nilai awal, dikalibrasi di evaluation/calibrate_intents.py) ---
KEYWORD_WEIGHT = 0.50            # bobot skor keyword rule pada skor akhir (sisanya bobot cosine TF-IDF); hasil kalibrasi
KEYWORD_SATURATION = 1           # jumlah keyword cocok yang sudah dianggap skor penuh; hasil kalibrasi
FUZZY_CUTOFF = 85                # skor kemiripan minimum (rapidfuzz ratio, 0-100) untuk koreksi typo.
                                 # Kalibrasi menyarankan 80-90; dipilih 85 agar 'resep' (80,0) tidak salah dikoreksi ke 'reset'
                                 # tetapi 'haloo' (88,9) tetap dikoreksi ke 'halo'
FUZZY_MIN_LEN = 4                # token lebih pendek dari ini tidak dikoreksi (terlalu berisiko)

# --- Fuzzy matching lanjutan (iterasi 3) ---
FUZZY_CUTOFF_STEM = 90           # koreksi tingkat stem lebih ketat: stem pendek membuat rasio mudah membengkak ('bandung' ~ 'banding' = 85,7)
FUZZY_ALIAS_CUTOFF = 85          # koreksi typo pada nama karier satu kata (mis. 'frontnd' -> 'frontend')
FUZZY_ALIAS_MIN_LEN = 6          # token dan alias minimal sepanjang ini; mencegah 'mobil' (kendaraan) dikoreksi ke 'mobile'
FUZZY_MAX_LEN_DIFF = 2           # selisih panjang maksimum antara kata dan kandidat koreksi
