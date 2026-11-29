"""Preprocessing teks untuk chatbot konsultasi karier.

Urutan tahapan (urutan penting, bahan Bab III laporan):
 1. case folding        : semua huruf menjadi huruf kecil
 2. normalisasi frasa   : 'front end' -> 'frontend', 'ui/ux' -> 'ui ux', dst. (kamus frasa)
 3. pembersihan simbol  : hapus tanda baca dan angka yang tersisa
 4. tokenisasi          : pisah berdasarkan spasi
 5. normalisasi slang   : 'gak' -> 'tidak', 'gimana' -> 'bagaimana', dst. (kamus slang)
 6. penghapusan stopword: kata fungsi yang tidak membawa makna intent
 7. stemming            : PySastrawi, kecuali kata dalam daftar 'dilindungi'

Tahap tambahan (opsional, mask=True) setelah normalisasi slang: MASKING ENTITAS KARIER.
Nama karier dan aliasnya (data/careers.json) diganti token 'karierx'. Alasan (temuan validasi
leave-one-out pada data latih): nama karier muncul di banyak intent berbeda sehingga mendominasi
kemiripan TF-IDF ("data analyst itu kerjanya ngapain" dianggap mirip "prospek kerja data analyst
gimana"). Dengan masking, kemiripan ditentukan oleh kata penanda intent (prospek, skill, roadmap,
tools, ...). Entitas yang terdeteksi dikembalikan terpisah untuk dipakai dialog manager.

Semua kamus ada di data/preprocessing_resources.json agar bisa disunting tanpa mengubah kode.

Catatan keterbatasan (bahan analisis): Sastrawi dapat over-stemming (mis. 'dikuasai' -> 'asai',
'jaringan' -> 'jaring'). Selama pencocokan memakai hasil stem yang konsisten pada data latih dan
pada masukan pengguna, efeknya kecil, tetapi hasil stem tidak boleh ditampilkan ke pengguna.
"""
import json
import re
from functools import lru_cache

from . import config
from .config import DATA_DIR

_RES = None
_STEMMER = None
MASK_TOKEN = "karierx"


def _resources():
    global _RES
    if _RES is None:
        with open(DATA_DIR / "preprocessing_resources.json", encoding="utf-8") as f:
            raw = json.load(f)
        _RES = {
            "frasa": raw["frasa"],
            "slang": raw["slang"],
            "stopword": set(raw["stopword"]),
            "dilindungi": set(raw["dilindungi"]),
        }
    return _RES


def _stemmer():
    global _STEMMER
    if _STEMMER is None:
        from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
        _STEMMER = StemmerFactory().create_stemmer()
    return _STEMMER


@lru_cache(maxsize=4096)
def _stem_token(token):
    if token == MASK_TOKEN or token in _resources()["dilindungi"]:
        return token
    return _stemmer().stem(token)


def _normalized_tokens(text):
    """Tahap 1-5: case folding, frasa, pembersihan simbol, tokenisasi, slang."""
    res = _resources()
    folded = (text if isinstance(text, str) else "").lower().strip()
    norm = folded
    for k, v in res["frasa"].items():
        norm = norm.replace(k, v)
    bersih = re.sub(r"[^a-z\s]", " ", norm)
    token = bersih.split()
    token_norm = []
    for t in token:
        token_norm.extend(res["slang"].get(t, t).split())
    return folded, norm, token, token_norm


@lru_cache(maxsize=1)
def _alias_regex():
    """Regex gabungan semua alias karier (terpanjang lebih dulu) dan peta alias -> id karier."""
    from .knowledge_base import load_careers
    _, careers = load_careers()
    peta = {}
    for c in careers:
        for al in set(c["alias"] + [c["nama"]]):
            toks = _normalized_tokens(al)[3]
            if toks:
                peta.setdefault(" ".join(toks), c["id"])
    urut = sorted(peta, key=len, reverse=True)
    pola = re.compile(r"(?<!\S)(" + "|".join(re.escape(a) for a in urut) + r")(?!\S)")
    return pola, peta


@lru_cache(maxsize=1)
def _kamus_alias_tunggal():
    """Alias karier satu kata yang cukup panjang (kandidat koreksi typo) dan himpunan semua token alias."""
    _, peta = _alias_regex()
    tunggal = [a for a in peta if " " not in a and len(a) >= config.FUZZY_ALIAS_MIN_LEN]
    semua = {t for a in peta for t in a.split()}
    return tunggal, semua


def _koreksi_alias(tokens):
    """Koreksi typo pada nama karier satu kata dengan fuzzy matching ('frontnd' -> 'frontend').
    Aturan pengaman agar kata biasa tidak ikut terkoreksi: panjang token dan alias minimal
    FUZZY_ALIAS_MIN_LEN, selisih panjang paling banyak FUZZY_MAX_LEN_DIFF, huruf pertama harus sama,
    rasio minimal FUZZY_ALIAS_CUTOFF, dan token yang sudah menjadi bagian alias, stopword, atau slang
    tidak disentuh. Alias lebih dari satu kata ('data scientist') tidak dikoreksi (keterbatasan)."""
    from rapidfuzz import fuzz, process
    tunggal, semua = _kamus_alias_tunggal()
    res = _resources()
    hasil, koreksi = [], []
    for t in tokens:
        if (len(t) < config.FUZZY_ALIAS_MIN_LEN or t in semua or t in res["stopword"] or t in res["slang"]):
            hasil.append(t)
            continue
        m = process.extractOne(t, tunggal, scorer=fuzz.ratio, score_cutoff=config.FUZZY_ALIAS_CUTOFF)
        if m and abs(len(t) - len(m[0])) <= config.FUZZY_MAX_LEN_DIFF and t[0] == m[0][0]:
            hasil.append(m[0])
            koreksi.append((t, m[0], round(m[1], 1)))
        else:
            hasil.append(t)
    return hasil, koreksi


def mask_careers(tokens, detail=False):
    """Ganti alias karier pada daftar token dengan MASK_TOKEN. Mengembalikan (token_baru, id_karier berurutan);
    bila detail=True juga mengembalikan daftar koreksi typo nama karier."""
    pola, peta = _alias_regex()
    tokens, koreksi = _koreksi_alias(tokens)
    ditemukan = []

    def _ganti(m):
        ditemukan.append(peta[m.group(1)])
        return MASK_TOKEN

    teks = pola.sub(_ganti, " ".join(tokens))
    if detail:
        return teks.split(), ditemukan, koreksi
    return teks.split(), ditemukan


def extract_careers(text):
    """Daftar id karier yang disebut pada teks (berurutan, boleh berulang)."""
    return mask_careers(_normalized_tokens(text)[3])[1]


def preprocess_steps(text, mask=False):
    """Mengembalikan hasil tiap tahap (untuk panel penjelasan AI dan laporan)."""
    res = _resources()
    asli = text if isinstance(text, str) else ""
    folded, norm, token, token_norm = _normalized_tokens(asli)

    karier, koreksi_karier = [], []
    if mask:
        token_norm, karier, koreksi_karier = mask_careers(token_norm, detail=True)

    token_bersih = [t for t in token_norm if t not in res["stopword"]]
    token_stem = [_stem_token(t) for t in token_bersih]

    return {
        "asli": asli,
        "case_folding": folded,
        "normalisasi_frasa": norm,
        "token": token,
        "normalisasi_slang": token_norm,
        "karier_terdeteksi": karier,
        "koreksi_karier": koreksi_karier,
        "tanpa_stopword": token_bersih,
        "stem": token_stem,
        "hasil": " ".join(token_stem),
    }


def preprocess(text, mask=False):
    """Hasil akhir berupa string token yang sudah distem, dipisah spasi."""
    return preprocess_steps(text, mask=mask)["hasil"]


def stem_tokens(tokens):
    """Stem daftar token (token dilindungi dan token masking tidak diubah)."""
    return [_stem_token(t) for t in tokens]


def tokens(text, mask=False):
    return preprocess_steps(text, mask=mask)["stem"]
