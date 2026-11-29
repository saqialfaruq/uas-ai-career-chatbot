"""Menjalankan skenario uji (evaluation/skenario_uji.json) ke chatbot sungguhan (DialogManager)
dan menghasilkan tabel: input, hasil diharapkan, hasil aktual, status, analisis.

Keluaran: docs/tabel_skenario_uji.md dan docs/tabel_skenario_uji.csv (UTF-8 dengan BOM agar terbaca Excel).
Jalankan dari root project:  python -m evaluation.run_scenarios
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from chatbot.dialog_manager import DialogManager


def kirim_langkah(dm, langkah, session):
    """Mengembalikan daftar respons. Langkah dict 'pembeda_pilih' memilih opsi pertanyaan pembeda
    yang mengarah ke karier tertentu (mensimulasikan pengguna dengan preferensi itu)."""
    hasil = []
    for st in langkah:
        if isinstance(st, dict) and "pembeda_pilih" in st:
            for _ in range(5):
                if session["mode"] != "pembeda":
                    break
                opsi = session["pending_pembeda"]["opsi"]
                idx = next((i for i, o in enumerate(opsi) if o["pilih"] == st["pembeda_pilih"]), 0)
                hasil.append(dm.handle(str(idx + 1), session))
        elif isinstance(st, dict) and "panjang" in st:
            hasil.append(dm.handle("x" * st["panjang"], session))
        else:
            hasil.append(dm.handle(st, session))
    return hasil


def evaluasi(c, hasil, session):
    r = hasil[c["langkah"]] if isinstance(c.get("langkah"), int) and c["langkah"] < len(hasil) else hasil[-1]
    t, pj = c["tipe"], r.get("penjelasan", {})
    teks = r["jawaban"].lower()
    if t == "mengandung":
        return c["teks"].lower() in teks
    if t == "tidak_mengandung":
        return c["teks"].lower() not in teks
    if t == "intent":
        return pj.get("intent") == c["nilai"]
    if t == "status_intent":
        return pj.get("status") == c["nilai"]
    if t == "mode":
        return r["mode"] == c["nilai"] if c.get("langkah") is not None else hasil[-1]["mode"] == c["nilai"]
    if t == "top1":
        return bool(session.get("hasil")) and session["hasil"][0] == c["nilai"]
    if t == "kartu":
        return r.get("kartu", {}).get("jenis") == c["nilai"]
    if t == "karier_kartu":
        k = r.get("kartu", {})
        return [k.get("a", {}).get("id"), k.get("b", {}).get("id")] == c["nilai"]
    if t == "konteks_dipakai":
        return pj.get("konteks_dipakai") is True
    if t == "state":
        return session.get(c["kunci"]) == c["nilai"]
    if t == "boost":
        return session.get("boost", {}).get(c["atribut"], 0) >= 1
    raise ValueError("tipe cek tidak dikenal: " + t)


def ringkas_respons(i, r):
    k, pj = r.get("kartu"), r.get("penjelasan", {})
    if k and k.get("jenis") == "rekomendasi":
        isi = "Rekomendasi: " + "; ".join("%d) %s %d%%" % (x["rank"], x["nama"], x["persen"]) for x in k["items"])
    elif k and k.get("jenis") == "perbandingan":
        isi = "Perbandingan %s vs %s" % (k["a"]["nama"], k["b"]["nama"])
    else:
        t = " ".join(r["jawaban"].split())
        isi = "\u201C" + (t[:120] + ("..." if len(t) > 120 else "")) + "\u201D"
    meta = []
    if pj.get("mode") == "tanya_jawab" and pj.get("top"):
        meta.append("intent=%s skor=%.2f status=%s" % (pj.get("intent") or "-", pj["top"][0]["skor"], pj.get("status")))
    if pj.get("konteks_dipakai"):
        meta.append("memakai konteks")
    return "L%d%s: %s" % (i + 1, (" [" + ", ".join(meta) + "]") if meta else "", isi)


def jalankan():
    dm = DialogManager()
    with open(ROOT / "evaluation" / "skenario_uji.json", encoding="utf-8") as f:
        daftar = json.load(f)["skenario"]
    baris = []
    for s in daftar:
        session = dm.new_session()
        hasil = kirim_langkah(dm, s["langkah"], session)
        cek = [(c, evaluasi(c, hasil, session)) for c in s["cek"]]
        ok = all(b for _, b in cek)
        tampil = s.get("tampilkan") or ([len(hasil) - 1] if len(hasil) > 1 else [0])
        if "tampilkan" not in s and s["id"] in ("T05", "T16", "T17", "T19"):
            tampil = list(range(len(hasil)))
        aktual = " | ".join(ringkas_respons(i, hasil[i]) for i in tampil)
        baris.append({**s, "aktual": aktual, "status": "SESUAI" if ok else "TIDAK SESUAI",
                      "gagal": [c for c, b in cek if not b]})
    return baris


def tulis(baris):
    n_ok = sum(b["status"] == "SESUAI" for b in baris)
    md = ["# Tabel skenario uji\n",
          "Dihasilkan otomatis oleh `python -m evaluation.run_scenarios` dari `evaluation/skenario_uji.json`. "
          "Hasil diharapkan ditulis sebelum sistem dijalankan; hasil aktual dan status berasal dari eksekusi chatbot yang sebenarnya.\n",
          "**Ringkasan:** %d dari %d skenario sesuai.\n" % (n_ok, len(baris)),
          "| ID | Kategori | Skenario | Input | Hasil diharapkan | Hasil aktual | Status | Analisis |", "|---|---|---|---|---|---|---|---|"]
    esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    for b in baris:
        md.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (b["id"], esc(b["kategori"]), esc(b["nama"]), esc(b["input_ringkas"]),
                  esc(b["diharapkan"]), esc(b["aktual"]), b["status"], esc(b.get("analisis", "(belum dianalisis)"))))
    (ROOT / "docs" / "tabel_skenario_uji.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(ROOT / "docs" / "tabel_skenario_uji.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Kategori", "Skenario", "Input", "Hasil diharapkan", "Hasil aktual", "Status", "Analisis"])
        for b in baris:
            w.writerow([b["id"], b["kategori"], b["nama"], b["input_ringkas"], b["diharapkan"], b["aktual"], b["status"], b.get("analisis", "")])
    return n_ok


def main():
    baris = jalankan()
    n_ok = tulis(baris)
    for b in baris:
        drift = ""
        if b.get("status_saat_dianalisis") and b["status_saat_dianalisis"] != b["status"]:
            drift = "  !! status berubah sejak dianalisis (%s), perbarui analisis" % b["status_saat_dianalisis"]
        print("%-4s %-13s %s%s" % (b["id"], b["status"], b["nama"], drift))
        for c in b["gagal"]:
            print("       cek gagal:", c)
    print("\nSesuai: %d/%d" % (n_ok, len(baris)))


if __name__ == "__main__":
    main()
