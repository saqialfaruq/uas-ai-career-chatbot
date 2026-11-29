"""Pengelola dialog (state machine) untuk chatbot konsultasi karier IT.

Mode sesi:
  bebas      : tanya-jawab bebas (intent recognition -> jawaban dari knowledge base)
  konsultasi : mengajukan 8 pertanyaan berskala 1-5, satu per satu, dengan validasi
  teks_bebas : langkah opsional: pengguna bercerita bebas; kata kunci memetakan ke atribut
  pembeda    : pertanyaan pembeda ketika dua karier teratas hampir sama skornya

Fitur (bahan Bab III dan IV laporan):
  - slot filling      : intent yang butuh karier tetapi tidak menyebutnya -> bot bertanya balik
  - memori konteks    : 'kalau frontend?' atau 'terus skillnya?' memakai topik sebelumnya
  - klarifikasi       : dua intent teratas terlalu dekat -> bot menawarkan dua pilihan
  - validasi input    : kosong, terlalu panjang, di luar skala 1-5
  - reset             : kapan saja ('ulang', 'reset', 'batal')

Seluruh status sesi disimpan dalam satu dict (lihat new_session) sehingga mudah disimpan di
server (Flask) dan diuji tanpa UI.
"""
import re

from . import config
from .intent_classifier import IntentClassifier
from .knowledge_base import (load_attribute_labels, load_careers, load_intents,
                             load_keyword_map, load_questions)
from .preprocessing import extract_careers, preprocess, preprocess_steps
from .recommender import recommend

ENTITY_INTENTS = ["gambaran_karier", "prospek_kerja", "skill_dibutuhkan", "roadmap_belajar",
                  "bahasa_tools", "portofolio_magang", "sertifikasi"]

LABEL_INTENT = {
    "sapaan": "menyapa", "tentang_bot": "tentang bot ini", "mulai_konsultasi": "memulai konsultasi",
    "gambaran_karier": "gambaran pekerjaan", "bandingkan_karier": "membandingkan karier",
    "belum_tahu_minat": "bingung minat", "prospek_kerja": "prospek kerja",
    "skill_dibutuhkan": "skill yang dibutuhkan", "roadmap_belajar": "roadmap belajar",
    "bahasa_tools": "bahasa dan tools", "portofolio_magang": "portofolio dan magang",
    "sertifikasi": "sertifikasi", "reset_ulang": "mengulang", "terima_kasih_penutup": "penutup",
}

OPSI_DEFAULT = ["Mulai konsultasi", "Bandingkan frontend dan backend", "Roadmap belajar data analyst"]
KATA_RESET = {"reset", "ulang", "restart", "batal", "batalkan", "ulangi"}
KATA_SETUJU = {"ya", "iya", "yap", "yup", "oke", "ok", "okey", "boleh", "mau", "siap", "yuk", "ayo", "lanjut", "gas", "sip", "baik", "mulai"}
KATA_TOLAK = {"nanti", "nanti dulu", "tidak dulu", "nggak dulu", "gak dulu", "ga dulu", "belum", "belum dulu", "tidak"}
KATA_LEWATI = {"lewati", "skip", "tidak ada", "nggak ada", "gak ada", "ga ada", "tidak", "nggak", "gak", "ga"}
DISCLAIMER = "(Info ringkas untuk prototipe akademik; verifikasi ke sumber resmi.)"


def _unik(daftar):
    hasil = []
    for x in daftar:
        if x not in hasil:
            hasil.append(x)
    return hasil


class DialogManager:
    def __init__(self):
        self.clf = IntentClassifier().fit()
        self.urutan, careers = load_careers()
        self.careers = {c["id"]: c for c in careers}
        self.label = load_attribute_labels()
        q = load_questions()
        self.pertanyaan, self.skala = q["pertanyaan"], q["skala"]
        self.teks_bebas, self.validasi = q["teks_bebas"], q["validasi"]
        data = load_intents()
        self.intents = {i["tag"]: i for i in data["intents"]}
        self.fallback, self.klarifikasi = data["fallback"], data["klarifikasi"]
        self.kw_atribut = {a: [k for k in (preprocess(x) for x in kws) if k]
                           for a, kws in load_keyword_map().items()}
        self._skala_label = {s["label"].lower(): s["nilai"] for s in self.skala}

    # ------------------------------------------------------------------ sesi
    @staticmethod
    def new_session():
        return {"mode": "bebas", "q_index": 0, "jawaban": [], "boost": {}, "pembeda": {},
                "pending_pembeda": None, "menunggu": None, "pending_klarifikasi": None,
                "tawarkan_konsultasi": False,
                "konteks_karier": [], "konteks_intent": None, "hasil": None}

    def _reset(self, session):
        session.clear()
        session.update(self.new_session())
        return self._resp("Sesi direset. Kamu bisa memulai konsultasi atau bertanya tentang karier IT.",
                          session, {"mode": "reset"}, OPSI_DEFAULT)

    # ------------------------------------------------------------- utilitas
    def _resp(self, jawaban, session, penjelasan=None, opsi=None, kartu=None):
        r = {"jawaban": jawaban, "opsi": opsi or [], "mode": session["mode"], "penjelasan": penjelasan or {}}
        if kartu is not None:
            r["kartu"] = kartu      # data terstruktur untuk UI (rekomendasi, perbandingan); teks tetap tersedia
        return r

    def reset(self, session):
        """Reset publik (dipakai endpoint /api/reset)."""
        return self._reset(session)

    @staticmethod
    def _is_setuju(teks):
        kata = re.findall(r"[a-z]+", teks.lower())
        return bool(kata) and len(kata) <= 3 and all(k in KATA_SETUJU for k in kata)

    @staticmethod
    def _is_reset(teks):
        return bool(set(preprocess(teks).split()) & KATA_RESET)

    def _validasi(self, pesan, session):
        if not isinstance(pesan, str) or not pesan.strip():
            if session["mode"] == "konsultasi":
                return self.validasi["pesan_kosong"]
            return "Pesan tidak boleh kosong. Ketik pertanyaanmu atau 'mulai konsultasi'."
        if len(pesan.strip()) > config.TEXT_MAX_LEN:
            return self.validasi["pesan_terlalu_panjang"]
        return None

    def _opsi_mode(self, session):
        m = session["mode"]
        if m == "konsultasi":
            return ["1", "2", "3", "4", "5", "Ulang"]
        if m == "teks_bebas":
            return ["Lewati"]
        if m == "pembeda" and session["pending_pembeda"]:
            return [o["label"] for o in session["pending_pembeda"]["opsi"]]
        return OPSI_DEFAULT

    def _nama(self, ids):
        return [self.careers[i]["nama"] for i in ids]

    # ------------------------------------------------------------ entry point
    def handle(self, pesan, session):
        err = self._validasi(pesan, session)
        if err:
            prefix = ""
            if session["mode"] == "konsultasi":
                prefix = "\n\n" + self._teks_pertanyaan(session["q_index"])
            return self._resp(err + prefix, session, {"mode": session["mode"], "validasi": "gagal"}, self._opsi_mode(session))
        teks = pesan.strip()
        mode = session["mode"]
        if mode == "konsultasi":
            return self._langkah_pertanyaan(teks, session)
        if mode == "teks_bebas":
            return self._langkah_teks_bebas(teks, session)
        if mode == "pembeda":
            return self._langkah_pembeda(teks, session)
        return self._tanya_jawab(teks, session)

    # --------------------------------------------------------- mode konsultasi
    def _teks_pertanyaan(self, i):
        q = self.pertanyaan[i]
        skala = ", ".join("%d = %s" % (s["nilai"], s["label"].lower()) for s in (self.skala[0], self.skala[-1]))
        return "Pertanyaan %d dari %d: %s\n(Skala: %s)" % (i + 1, len(self.pertanyaan), q["teks"], skala)

    def _mulai_konsultasi(self, session):
        session.update({"mode": "konsultasi", "q_index": 0, "jawaban": [], "boost": {}, "pembeda": {},
                        "pending_pembeda": None, "hasil": None, "menunggu": None, "pending_klarifikasi": None})
        return self._resp("Oke, kita mulai konsultasi. Jawab dengan angka 1 sampai 5. Ketik 'ulang' kapan saja untuk membatalkan.\n\n"
                          + self._teks_pertanyaan(0), session, {"mode": "konsultasi", "langkah": "mulai", "profil_sementara": {}}, self._opsi_mode(session))

    def _parse_skala(self, teks):
        t = teks.strip().lower()
        m = re.fullmatch(r"([1-5])(\s*[-.:)]\s*.*)?", t)
        if m:
            return int(m.group(1))
        return self._skala_label.get(t.strip(" .!"))

    def _langkah_pertanyaan(self, teks, session):
        if self._is_reset(teks):
            return self._reset(session)
        nilai = self._parse_skala(teks)
        i = session["q_index"]
        if nilai is None:
            pesan = (self.validasi["pesan_di_luar_rentang"] if re.fullmatch(r"-?\d+", teks)
                     else "Jawab dengan angka 1 sampai 5, atau ketik 'ulang' untuk membatalkan.")
            return self._resp(pesan + "\n\n" + self._teks_pertanyaan(i), session,
                              {"mode": "konsultasi", "validasi": "gagal", "masukan": teks}, self._opsi_mode(session))
        session["jawaban"].append(nilai)
        session["q_index"] += 1
        if session["q_index"] < len(self.pertanyaan):
            return self._resp(self._teks_pertanyaan(session["q_index"]), session,
                              {"mode": "konsultasi", "tersimpan": {self.pertanyaan[i]["atribut"]: nilai},
                               "profil_sementara": dict(zip(self.urutan, session["jawaban"]))}, self._opsi_mode(session))
        session["mode"] = "teks_bebas"
        return self._resp(self.teks_bebas["prompt"] + "\n(Ketik 'lewati' untuk melanjutkan tanpa bercerita.)", session,
                          {"mode": "teks_bebas", "jawaban": dict(zip(self.urutan, session["jawaban"])),
                           "profil_sementara": dict(zip(self.urutan, session["jawaban"]))}, self._opsi_mode(session))

    # ------------------------------------------------------------- teks bebas
    def _boost(self, teks):
        padded = " " + preprocess(teks) + " "
        tambahan, terdeteksi = {}, {}
        for a, kws in self.kw_atribut.items():
            hits = [k for k in kws if (" " + k + " ") in padded]
            if hits:
                tambahan[a] = min(len(hits) * self.teks_bebas["bobot_per_kata_kunci"],
                                  self.teks_bebas["batas_maksimum_tambahan_per_atribut"])
                terdeteksi[a] = hits
        return tambahan, terdeteksi

    def _langkah_teks_bebas(self, teks, session):
        if self._is_reset(teks):
            return self._reset(session)
        terdeteksi = {}
        if teks.lower().strip(" .!") in KATA_LEWATI:
            session["boost"] = {}
        else:
            session["boost"], terdeteksi = self._boost(teks)
        catatan = ""
        if terdeteksi:
            catatan = "Dari ceritamu, aku menangkap minat: " + ", ".join(self.label[a] for a in terdeteksi) + ".\n\n"
        return self._hitung_rekomendasi(session, catatan, terdeteksi)

    # ---------------------------------------------------------- rekomendasi
    def _vektor(self, session):
        return [min(5, v + session["boost"].get(a, 0)) for a, v in zip(self.urutan, session["jawaban"])]

    def _hitung_rekomendasi(self, session, catatan="", terdeteksi=None):
        vec = self._vektor(session)
        hasil = recommend(vec, session["pembeda"])
        peng = {"mode": "rekomendasi", "vektor_pengguna": dict(zip(self.urutan, vec)),
                "boost_teks_bebas": session["boost"], "kata_kunci_terdeteksi": terdeteksi or {},
                "pembeda_terjawab": dict(session["pembeda"]), "status": hasil["status"]}
        if hasil["status"] == "jawaban_seragam":
            session.update({"mode": "konsultasi", "q_index": 0, "jawaban": [], "boost": {}})
            return self._resp("Jawabanmu hampir sama untuk semua pertanyaan, jadi aku belum bisa membedakan minatmu. "
                              "Coba ulangi dan beri nilai yang lebih bervariasi.\n\n" + self._teks_pertanyaan(0),
                              session, peng, self._opsi_mode(session))
        if hasil["status"] == "perlu_pembeda":
            p = hasil["pertanyaan_pembeda"]
            session.update({"mode": "pembeda", "pending_pembeda": p})
            peng["kandidat_bersaing"] = hasil["kandidat"]
            baris = ["%d. %s" % (i + 1, o["label"]) for i, o in enumerate(p["opsi"])]
            return self._resp(catatan + "Beberapa karier skornya hampir sama (" + ", ".join(self._nama(hasil["kandidat"])) +
                              "). Satu pertanyaan lagi supaya lebih jelas:\n" + p["pertanyaan"] + "\n" + "\n".join(baris),
                              session, peng, self._opsi_mode(session))
        # status ok
        session["mode"] = "bebas"
        session["pending_pembeda"] = None
        top = hasil["top"]
        session["hasil"] = [t["id"] for t in top]
        session["konteks_karier"] = [top[0]["id"]]
        session["konteks_intent"] = None
        baris = []
        for n, t in enumerate(top, 1):
            persen = int(round(min(1.0, t["skor"]) * 100))
            alasan = ", ".join(self.label[a] for a in t["alasan"])
            baris.append("%d. %s (kecocokan %d%%)\n   Atribut yang paling menyumbang: %s" % (n, t["nama"], persen, alasan))
        peng["top"] = [{"id": t["id"], "nama": t["nama"], "skor": round(t["skor"], 4), "alasan": t["alasan"]} for t in top]
        peng["profil_karier"] = {t["id"]: dict(self.careers[t["id"]]["atribut"]) for t in top}
        peng["profil_sementara"] = dict(peng["vektor_pengguna"])
        jawab = (catatan + "Rekomendasi karier untukmu:\n" + "\n".join(baris) +
                 "\n\nSkor adalah indeks kecocokan dari prototipe ini, bukan penilaian pasti. "
                 "Tanyakan lanjutan, misalnya roadmap belajar atau skill untuk " + top[0]["nama"] + ".")
        opsi = ["Roadmap belajar " + top[0]["nama"], "Skill " + top[0]["nama"], "Mulai ulang"]
        kartu = {
            "jenis": "rekomendasi",
            "pembuka": (catatan + "Rekomendasi karier untukmu:").strip(),
            "items": [{"rank": n, "id": t["id"], "nama": t["nama"],
                       "persen": int(round(min(1.0, t["skor"]) * 100)),
                       "alasan": [self.label[a] for a in t["alasan"]]} for n, t in enumerate(top, 1)],
            "penutup": ("Skor adalah indeks kecocokan dari prototipe ini, bukan penilaian pasti. "
                        "Tanyakan lanjutan, misalnya roadmap belajar atau skill untuk " + top[0]["nama"] + "."),
        }
        return self._resp(jawab, session, peng, opsi, kartu)

    # ----------------------------------------------------------------- pembeda
    def _pilih_opsi(self, teks, opsi, kunci="label"):
        t = teks.strip().lower()
        m = re.fullmatch(r"(\d)", t)
        if m and 1 <= int(m.group(1)) <= len(opsi):
            return opsi[int(m.group(1)) - 1]
        q = set(preprocess(teks).split())
        if not q:
            return None
        skor = []
        for o in opsi:
            lab = set(preprocess(o[kunci]).split())
            skor.append(len(q & lab) / max(1, len(lab)))
        best = max(skor)
        if best >= 0.5 and skor.count(best) == 1:
            return opsi[skor.index(best)]
        return None

    def _langkah_pembeda(self, teks, session):
        if self._is_reset(teks):
            return self._reset(session)
        p = session["pending_pembeda"]
        pilih = self._pilih_opsi(teks, p["opsi"])
        if pilih is None:
            baris = ["%d. %s" % (i + 1, o["label"]) for i, o in enumerate(p["opsi"])]
            return self._resp("Aku belum menangkap pilihanmu. Pilih 1 atau 2:\n" + p["pertanyaan"] + "\n" + "\n".join(baris),
                              session, {"mode": "pembeda", "validasi": "gagal"}, self._opsi_mode(session))
        session["pembeda"]["|".join(sorted(p["karier"]))] = pilih["pilih"]
        session["pending_pembeda"] = None
        return self._hitung_rekomendasi(session, "Oke, dicatat: %s.\n\n" % pilih["label"])

    # ------------------------------------------------------------- tanya jawab
    def _penjelasan(self, r, teks="", konteks=False, **extra):
        pre = preprocess_steps(teks, mask=True) if teks else {}
        d = {"mode": "tanya_jawab", "status": r["status"], "intent": r["intent"],
             "top": r["top"], "koreksi_typo": r["koreksi"], "koreksi_karier": pre.get("koreksi_karier", []), "stem": r["stem"],
             "karier_terdeteksi": r["karier"], "alasan_keputusan": r["alasan"], "konteks_dipakai": konteks,
             "ambang": {"intent": config.INTENT_THRESHOLD, "margin": config.AMBIGUITY_MARGIN_INTENT},
             "preprocessing": {k: pre.get(k) for k in ("asli", "case_folding", "normalisasi_slang", "tanpa_stopword", "stem")} if pre else {}}
        d.update(extra)
        return d

    def _tanya_jawab(self, teks, session):
        if self._is_reset(teks) and len(teks.split()) <= 4:
            return self._reset(session)

        # 0) bot baru menawarkan konsultasi dan pengguna menjawab setuju ('ya', 'boleh', ...)
        if session.get("tawarkan_konsultasi"):
            session["tawarkan_konsultasi"] = False
            if self._is_setuju(teks):
                return self._mulai_konsultasi(session)
            if teks.lower().strip(" .!") in KATA_TOLAK:
                return self._resp("Oke, santai saja. Kapan pun kamu siap, ketik 'mulai konsultasi'. Sementara itu kamu bisa bertanya soal karier tertentu.",
                                  session, {"mode": "tanya_jawab", "tawaran_ditolak": True}, OPSI_DEFAULT)

        # 1) klarifikasi yang tertunda
        pk = session.get("pending_klarifikasi")
        if pk:
            session["pending_klarifikasi"] = None
            opsi = [{"label": LABEL_INTENT[t], "tag": t} for t in pk["pilihan"]]
            pilih = self._pilih_opsi(teks, opsi)
            if pilih:
                return self._jalankan(pilih["tag"], pk["karier"], session, {"mode": "tanya_jawab", "klarifikasi_dipilih": pilih["tag"]}, teks)

        r = self.clf.predict(teks)
        karier = r["karier"]
        status, intent = r["status"], r["intent"]

        # 2) slot filling yang tertunda: pengguna menyebut karier yang diminta
        mt = session.get("menunggu")
        if mt:
            session["menunggu"] = None
            if karier:
                gabung = _unik(mt["terkumpul"] + karier)
                return self._jalankan(mt["intent"], gabung, session, self._penjelasan(r, teks=teks, slot_terisi=True), teks)

        # 3) memori konteks: 'kalau frontend?' memakai intent entitas sebelumnya
        if status != "ok" and karier and session.get("konteks_intent") in ENTITY_INTENTS:
            return self._jalankan(session["konteks_intent"], karier, session,
                                 self._penjelasan(r, teks=teks, konteks=True, intent_konteks=session["konteks_intent"]), teks)

        if status == "fallback":
            return self._resp(self.fallback["jawaban"][0], session, self._penjelasan(r, teks=teks), OPSI_DEFAULT)
        if status == "klarifikasi":
            t1, t2 = r["top"][0]["tag"], r["top"][1]["tag"]
            session["pending_klarifikasi"] = {"pilihan": [t1, t2], "karier": karier, "pesan": teks}
            jawab = self.klarifikasi["jawaban"].format(intent_1=LABEL_INTENT[t1], intent_2=LABEL_INTENT[t2])
            return self._resp(jawab, session, self._penjelasan(r, teks=teks), [LABEL_INTENT[t1], LABEL_INTENT[t2]])
        return self._jalankan(intent, karier, session, self._penjelasan(r, teks=teks), teks)

    # ----------------------------------------------------------- jalankan intent
    def _jalankan(self, intent, karier, session, peng, teks):
        karier = _unik(karier)
        if intent == "mulai_konsultasi":
            return self._mulai_konsultasi(session)
        if intent == "reset_ulang":
            return self._reset(session)
        if intent == "belum_tahu_minat":
            session["tawarkan_konsultasi"] = True
            return self._resp(self.intents[intent]["jawaban"][0] + " Mau mulai sekarang? (jawab 'ya' atau tekan tombol)", session, peng, ["Ya, mulai", "Nanti dulu"])
        if intent in ("sapaan", "tentang_bot", "terima_kasih_penutup"):
            session["konteks_intent"] = None
            return self._resp(self.intents[intent]["jawaban"][0], session, peng, OPSI_DEFAULT)
        if intent == "bandingkan_karier":
            return self._bandingkan(karier, session, peng)
        if intent in ENTITY_INTENTS:
            return self._jawab_entitas(intent, karier, session, peng)
        return self._resp(self.fallback["jawaban"][0], session, peng, OPSI_DEFAULT)

    def _daftar_pilihan(self):
        return ", ".join(c["nama"] for c in self.careers.values())

    def _jawab_entitas(self, intent, karier, session, peng):
        konteks = False
        if not karier and session["konteks_karier"]:
            karier, konteks = list(session["konteks_karier"]), True
        if not karier:
            session["menunggu"] = {"intent": intent, "terkumpul": []}
            tmpl = self.intents[intent]["jawaban_tanpa_entitas"].format(daftar_karier=self._daftar_pilihan())
            return self._resp(tmpl, session, peng, [c["nama"] for c in list(self.careers.values())[:6]])
        karier = karier[:3]
        bagian = []
        for cid in karier:
            bagian.append(self._render(intent, self.careers[cid]))
        session["konteks_karier"] = karier
        session["konteks_intent"] = intent
        awal = ("(Melanjutkan topik %s.)\n" % ", ".join(self._nama(karier))) if konteks else ""
        peng = dict(peng, konteks_dipakai=konteks or peng.get("konteks_dipakai", False), karier_dijawab=karier)
        return self._resp(awal + "\n\n".join(bagian) + "\n\n" + DISCLAIMER, session, peng,
                          ["Roadmap belajar " + self.careers[karier[0]]["nama"], "Skill " + self.careers[karier[0]]["nama"], "Mulai konsultasi"])

    def _render(self, intent, c):
        peta = {
            "nama": c["nama"], "deskripsi": c["deskripsi"], "prospek": c["prospek"],
            "skill": ", ".join(c["skill"]), "tools": ", ".join(c["tools"]),
            "roadmap": "\n" + "\n".join("%d. %s" % (i + 1, s) for i, s in enumerate(c["roadmap"])),
            "portofolio": "; ".join(c["portofolio"]), "sertifikasi": ", ".join(c["sertifikasi"]),
        }
        if intent == "sertifikasi" and not c["sertifikasi"]:
            return ("Belum ada daftar sertifikasi di basis pengetahuanku untuk %s. Ide portofolio yang bisa dipakai: %s."
                    % (c["nama"], peta["portofolio"]))
        return self.intents[intent]["jawaban_template"].format(**peta)

    def _bandingkan(self, karier, session, peng):
        if len(karier) == 1 and session["konteks_karier"]:
            lain = [k for k in session["konteks_karier"] if k != karier[0]]
            karier = karier + lain[:1]
        if len(karier) < 2:
            session["menunggu"] = {"intent": "bandingkan_karier", "terkumpul": karier}
            tmpl = self.intents["bandingkan_karier"]["jawaban_tanpa_entitas"].format(daftar_karier=self._daftar_pilihan())
            return self._resp(tmpl, session, peng, [c["nama"] for c in list(self.careers.values())[:6]])
        a, b = self.careers[karier[0]], self.careers[karier[1]]
        selisih = sorted(self.urutan, key=lambda x: abs(a["atribut"][x] - b["atribut"][x]), reverse=True)[:3]
        baris = ["%s: %s" % (a["nama"], a["deskripsi"]), "%s: %s" % (b["nama"], b["deskripsi"]),
                 "Perbedaan atribut terbesar (skor 0-5):"]
        for x in selisih:
            baris.append("- %s: %s %d vs %s %d" % (self.label[x], a["nama"], a["atribut"][x], b["nama"], b["atribut"][x]))
        session["konteks_karier"] = [karier[0], karier[1]]
        session["konteks_intent"] = None
        tabel = [{"atribut": self.label[x], a["id"]: a["atribut"][x], b["id"]: b["atribut"][x]} for x in self.urutan]
        kartu = {"jenis": "perbandingan",
                 "a": {"id": a["id"], "nama": a["nama"], "deskripsi": a["deskripsi"]},
                 "b": {"id": b["id"], "nama": b["nama"], "deskripsi": b["deskripsi"]},
                 "atribut": [{"label": self.label[x], "a": a["atribut"][x], "b": b["atribut"][x]} for x in self.urutan],
                 "penutup": DISCLAIMER}
        peng = dict(peng, tabel_atribut=tabel, profil_karier={a["id"]: dict(a["atribut"]), b["id"]: dict(b["atribut"])})
        return self._resp("\n".join(baris) + "\n\n" + DISCLAIMER, session, peng,
                          ["Mulai konsultasi", "Roadmap belajar " + a["nama"], "Roadmap belajar " + b["nama"]], kartu)
