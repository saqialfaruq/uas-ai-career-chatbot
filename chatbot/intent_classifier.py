"""Pengenalan intent: TF-IDF + cosine similarity, keyword rule, dan fuzzy matching typo.

Alur (bahan Bab III dan IV laporan):
 1. Setiap contoh kalimat latih dipreprocess (chatbot/preprocessing.py, dengan masking nama
    karier menjadi token 'karierx') lalu diubah menjadi vektor TF-IDF (unigram + bigram, sublinear tf).
 2. Masukan pengguna dipreprocess. Typo dikoreksi dua tingkat memakai fuzzy matching (rapidfuzz):
    (a) tingkat KATA, sebelum stemming, terhadap kosakata bentuk asli data latih ('blajar' -> 'belajar');
    (b) tingkat STEM sebagai cadangan dengan cutoff lebih ketat. Typo nama karier ditangani saat
    masking (chatbot/preprocessing.py). Semua koreksi dikembalikan agar dapat dijelaskan.
 3. Skor cosine dihitung terhadap SEMUA contoh latih. Skor intent = skor contoh paling mirip
    (pendekatan nearest-example, sehingga satu contoh yang sangat cocok sudah cukup).
 4. Skor keyword = jumlah keyword intent yang muncul pada masukan (jenuh pada KEYWORD_SATURATION).
 5. Skor akhir = (1 - KEYWORD_WEIGHT) * cosine + KEYWORD_WEIGHT * keyword.
 6. Keputusan: skor tertinggi < INTENT_THRESHOLD -> fallback; selisih skor #1 dan #2 <
    AMBIGUITY_MARGIN_INTENT -> klarifikasi; selain itu -> intent diterima.

Keluaran selalu menyertakan top-k kandidat beserta rinciannya agar dapat ditampilkan pada
panel penjelasan AI (output yang dapat dijelaskan).
"""
from rapidfuzz import fuzz, process
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from . import config
from .knowledge_base import load_intents
from .preprocessing import MASK_TOKEN, preprocess, preprocess_steps, stem_tokens

_TOKEN_PATTERN = r"(?u)\b\w+\b"


class IntentClassifier:
    def __init__(self, threshold=None, margin=None, keyword_weight=None):
        self.threshold = config.INTENT_THRESHOLD if threshold is None else threshold
        self.margin = config.AMBIGUITY_MARGIN_INTENT if margin is None else margin
        self.keyword_weight = config.KEYWORD_WEIGHT if keyword_weight is None else keyword_weight
        self._fitted = False

    # ------------------------------------------------------------------ latih
    def fit(self, intents=None, exclude_example=None):
        """intents: daftar intent (seperti pada data/intents.json). Bila None, dimuat dari file.
        exclude_example: pasangan (tag, kalimat) yang dikeluarkan dari data latih
        (dipakai untuk validasi leave-one-out pada kalibrasi)."""
        data = intents if intents is not None else load_intents()["intents"]
        self.examples = []        # (tag, kalimat asli, kalimat terproses)
        self.keywords = {}        # tag -> daftar keyword terproses
        surface = set()           # kosakata bentuk asli (setelah slang dan stopword, sebelum stemming)
        self.tags = []
        for it in data:
            self.tags.append(it["tag"])
            self.keywords[it["tag"]] = [k for k in (preprocess(x, mask=True) for x in it.get("keyword", [])) if k]
            for x in it.get("keyword", []):
                surface.update(preprocess_steps(x, mask=True)["tanpa_stopword"])
            for s in it["contoh_kalimat"]:
                if exclude_example is not None and (it["tag"], s) == tuple(exclude_example):
                    continue
                st = preprocess_steps(s, mask=True)
                if st["hasil"]:
                    self.examples.append((it["tag"], s, st["hasil"]))
                    surface.update(st["tanpa_stopword"])
        surface.discard(MASK_TOKEN)
        self.surface_vocab = sorted(surface)
        corpus = [e[2] for e in self.examples]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, token_pattern=_TOKEN_PATTERN)
        self.matrix = self.vectorizer.fit_transform(corpus)
        self.vocab = [t for t in self.vectorizer.vocabulary_ if " " not in t]
        self._fitted = True
        return self

    # ------------------------------------------------------------- fuzzy typo
    @staticmethod
    def _terima(t, m):
        """Aturan pengaman koreksi: selisih panjang kecil dan huruf pertama sama."""
        return abs(len(t) - len(m)) <= config.FUZZY_MAX_LEN_DIFF and t[0] == m[0]

    def _koreksi_kata(self, kata):
        """Tingkat kata (sebelum stemming): koreksi kata asing ke kosakata bentuk asli yang paling mirip."""
        known = set(self.surface_vocab)
        hasil, koreksi = [], []
        for t in kata:
            if t in known or t == MASK_TOKEN or len(t) < config.FUZZY_MIN_LEN:
                hasil.append(t)
                continue
            m = process.extractOne(t, self.surface_vocab, scorer=fuzz.ratio, score_cutoff=config.FUZZY_CUTOFF)
            if m and self._terima(t, m[0]):
                hasil.append(m[0])
                koreksi.append((t, m[0], round(m[1], 1), "kata"))
            else:
                hasil.append(t)
        return hasil, koreksi

    def _correct(self, token_list):
        """Tingkat stem (cadangan, cutoff lebih ketat). Mengembalikan (token, koreksi)."""
        vocab = set(self.vocab)
        hasil, koreksi = [], []
        for t in token_list:
            if t in vocab or t == MASK_TOKEN or len(t) < config.FUZZY_MIN_LEN:
                hasil.append(t)
                continue
            m = process.extractOne(t, self.vocab, scorer=fuzz.ratio, score_cutoff=config.FUZZY_CUTOFF_STEM)
            if m and self._terima(t, m[0]):
                hasil.append(m[0])
                koreksi.append((t, m[0], round(m[1], 1), "stem"))
            else:
                hasil.append(t)
        return hasil, koreksi

    # ----------------------------------------------------------------- prediksi
    def _keyword_hits(self, tag, query_tokens):
        padded = " " + " ".join(query_tokens) + " "
        return [k for k in self.keywords[tag] if (" " + k + " ") in padded]

    def predict(self, text, top_k=3):
        if not self._fitted:
            raise RuntimeError("Panggil fit() terlebih dahulu")
        steps = preprocess_steps(text, mask=True)
        karier = steps["karier_terdeteksi"]
        if not steps["stem"]:
            return {"status": "fallback", "intent": None, "top": [], "koreksi": [], "stem": [], "karier": karier,
                    "alasan": "masukan kosong setelah preprocessing"}
        kata, koreksi_kata = self._koreksi_kata(steps["tanpa_stopword"])
        stem, koreksi_stem = self._correct(stem_tokens(kata))
        koreksi = koreksi_kata + koreksi_stem
        qvec = self.vectorizer.transform([" ".join(stem)])
        sims = cosine_similarity(qvec, self.matrix)[0]

        best = {}  # tag -> (cosine, indeks contoh)
        for i, (tag, _, _) in enumerate(self.examples):
            if tag not in best or sims[i] > best[tag][0]:
                best[tag] = (float(sims[i]), i)

        kandidat = []
        for tag in self.tags:
            cos, idx = best.get(tag, (0.0, None))
            hits = self._keyword_hits(tag, stem)
            kw = min(1.0, len(hits) / config.KEYWORD_SATURATION)
            skor = (1 - self.keyword_weight) * cos + self.keyword_weight * kw
            kandidat.append({
                "tag": tag, "skor": round(skor, 4), "cosine": round(cos, 4),
                "keyword_skor": round(kw, 4), "keyword_cocok": hits,
                "contoh_terdekat": self.examples[idx][1] if idx is not None else None,
            })
        kandidat.sort(key=lambda d: d["skor"], reverse=True)
        top = kandidat[:top_k]

        if top[0]["skor"] < self.threshold:
            status, intent, alasan = "fallback", None, "skor tertinggi di bawah ambang"
        elif len(top) > 1 and (top[0]["skor"] - top[1]["skor"]) < self.margin:
            status, intent, alasan = "klarifikasi", None, "dua intent teratas terlalu dekat"
        else:
            status, intent, alasan = "ok", top[0]["tag"], "skor melewati ambang dengan selisih cukup"
        return {"status": status, "intent": intent, "top": top, "koreksi": koreksi,
                "stem": stem, "karier": karier, "alasan": alasan}
