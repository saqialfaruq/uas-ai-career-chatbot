"""Membuat kunci label dan pesan siap kirim untuk pengumpulan data uji dari teman.

Sumber kebenaran: daftar KARTU di bawah. Keluaran:
  data/uji_teman/kunci_label.json    (HANYA untuk kamu; berisi label)
  data/uji_teman/pesan_set_A.txt, _B.txt, _C.txt   (dikirim ke teman; TANPA label)
Jalankan:  python tools/buat_pesan_teman.py
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "uji_teman"

# (intent, karier_diharapkan, situasi untuk set A, B, C). Urutan intent = nomor kartu 1..15 pada tiap set.
KARTU = [
    ("sapaan", [], [
        "Kamu baru membuka chatbot ini dan mau menyapa dulu.",
        "Kamu menyapa bot ini di pagi hari, sambil santai.",
        "Kamu membuka obrolan dengan bot, mau menyapa seperti ke teman."]),
    ("tentang_bot", [], [
        "Kamu belum tahu bot ini bisa apa saja. Tanyakan kemampuannya.",
        "Kamu penasaran siapa atau apa sebenarnya bot ini.",
        "Kamu ingin tahu bot ini dibuat untuk apa."]),
    ("mulai_konsultasi", [], [
        "Kamu minta bot membantu memilihkan karier IT yang cocok untukmu.",
        "Kamu ingin ikut tes untuk mencari tahu cocoknya kerja di bidang IT apa.",
        "Kamu minta dikonsultasikan soal arah karier IT-mu."]),
    ("gambaran_karier", [["data_analyst"], ["uiux"], ["cybersecurity"]], [
        "Kamu ingin tahu pekerjaan sehari-hari seorang Data Analyst itu seperti apa.",
        "Kamu ingin tahu apa itu UI/UX Designer dan apa kerjanya.",
        "Kamu penasaran Cybersecurity itu kerjaannya apa."]),
    ("bandingkan_karier", [["frontend", "backend"], ["data_analyst", "data_scientist"], ["qa_tester", "mobile"]], [
        "Kamu bingung beda antara Frontend dan Backend. Tanyakan perbedaannya.",
        "Kamu ingin membandingkan Data Analyst dengan Data Scientist.",
        "Kamu bimbang antara QA Tester dan Mobile Developer. Tanyakan bedanya."]),
    ("belum_tahu_minat", [], [
        "Kamu bilang ke bot bahwa kamu belum tahu sama sekali minatmu di IT.",
        "Kamu curhat ke bot kalau kamu bingung mau memilih bidang apa.",
        "Kamu merasa semua bidang IT kelihatan menarik sampai sulit memilih. Ceritakan itu ke bot."]),
    ("prospek_kerja", [["network_cloud_devops"], ["backend"], ["uiux"]], [
        "Kamu ingin tahu apakah karier DevOps masih punya peluang kerja bagus.",
        "Kamu ingin tahu prospek kerja Backend Developer ke depannya.",
        "Kamu ingin tahu masa depan karier UI/UX Designer."]),
    ("skill_dibutuhkan", [["frontend"], ["data_scientist"], ["it_support_sysadmin"]], [
        "Kamu ingin tahu skill apa saja yang harus dikuasai untuk jadi Frontend Developer.",
        "Kamu ingin tahu kemampuan yang dibutuhkan untuk jadi Data Scientist.",
        "Kamu ingin tahu syarat keahlian untuk jadi IT Support."]),
    ("roadmap_belajar", [["backend"], ["cybersecurity"], ["data_analyst"]], [
        "Kamu mau mulai belajar jadi Backend Developer dari nol. Tanyakan urutan belajarnya.",
        "Kamu ingin tahu langkah belajar Cybersecurity dari awal.",
        "Kamu ingin tahu mulai belajar Data Analyst dari mana."]),
    ("bahasa_tools", [["mobile"], ["uiux"], ["qa_tester"]], [
        "Kamu ingin tahu bahasa pemrograman atau tools yang dipakai Mobile Developer.",
        "Kamu ingin tahu software yang dipakai UI/UX Designer.",
        "Kamu ingin tahu tools yang biasa dipakai QA Tester."]),
    ("portofolio_magang", [["frontend"], ["data_analyst"], ["uiux"]], [
        "Kamu ingin tahu proyek apa yang cocok untuk portofolio Frontend Developer.",
        "Kamu ingin tahu cara mencari magang di bidang Data Analyst.",
        "Kamu ingin tahu portofolio seperti apa yang bagus untuk UI/UX Designer."]),
    ("sertifikasi", [["network_cloud_devops"], ["it_support_sysadmin"], ["cybersecurity"]], [
        "Kamu ingin tahu sertifikasi apa yang cocok untuk DevOps.",
        "Kamu ingin tahu apakah perlu sertifikat untuk jadi IT Support.",
        "Kamu ingin tahu sertifikasi untuk Cybersecurity."]),
    ("reset_ulang", [], [
        "Di tengah konsultasi kamu salah menjawab dan ingin mengulang semua pertanyaan dari yang pertama.",
        "Kamu mau menghapus semua jawaban tes dan mulai lagi.",
        "Kamu ingin membatalkan konsultasi yang sedang berjalan."]),
    ("terima_kasih_penutup", [], [
        "Kamu sudah puas dengan jawaban bot dan ingin berterima kasih.",
        "Kamu mau menutup obrolan sambil mengucapkan terima kasih.",
        "Kamu pamit dari obrolan setelah mendapat info yang kamu cari."]),
    ("fallback", [], [
        "Tanyakan sesuatu tentang makanan atau memasak ke bot ini (bukan soal karier IT).",
        "Tanyakan sesuatu soal cuaca, hiburan, atau olahraga ke bot ini.",
        "Minta tolong bot mengerjakan sesuatu yang sama sekali bukan soal karier IT, misalnya tugas kuliah umum."]),
]
SETS = ["A", "B", "C"]
TERSEGEL = "C"

PESAN = """Halo! Aku lagi mengerjakan tugas kuliah (chatbot konsultasi karier IT) dan butuh bantuanmu untuk menguji. Cuma sekitar 5 menit ya.

CARANYA
1. Di bawah ada 15 situasi. Untuk tiap situasi, ketik SATU kalimat seperti kamu mengetik ke chatbot lewat HP: bahasa sehari-hari, singkatan, bahasa gaul, semuanya boleh.
2. Tulis spontan. Jangan dikoreksi walau ada salah ketik, dan jangan sengaja membuat salah ketik juga. Biarkan natural.
3. Jangan mencontek atau mencari contoh kalimat dari mana pun.
4. Balas dengan satu baris per situasi, formatnya KODE: kalimatmu
   (contoh format saja: {kode1}: <kalimatmu di sini>)
5. Jawabanmu anonim dan hanya dipakai untuk menguji tugas ini. Jangan tulis data pribadi.

SITUASI (SET {s})
{baris}

Makasih banyak sudah membantu!
"""


def main():
    kunci = []
    for si, s in enumerate(SETS):
        for ni, (intent, karier, situasi) in enumerate(KARTU, 1):
            kunci.append({"kode": "%s%d" % (s, ni), "set": s, "intent": intent,
                          "karier": karier[si] if karier else [], "situasi": situasi[si]})
    meta = {"versi": "0.1", "set_tersegel": TERSEGEL,
            "catatan": "HANYA UNTUK PEMILIK PROYEK. Jangan kirim berkas ini ke teman. Set tersegel (C) dipakai sebagai uji akhir: detail kesalahannya tidak ditampilkan sebelum perbaikan sistem selesai."}
    (OUT / "kunci_label.json").write_text(json.dumps({"_meta": meta, "kartu": kunci}, ensure_ascii=False, indent=2), encoding="utf-8")
    for s in SETS:
        baris = "\n".join("%s. %s" % (k["kode"], k["situasi"]) for k in kunci if k["set"] == s)
        (OUT / ("pesan_set_%s.txt" % s)).write_text(PESAN.format(kode1=s + "1", s=s, baris=baris), encoding="utf-8")
    print(len(kunci), "kartu; pesan untuk set", ", ".join(SETS), "ditulis di", OUT)


if __name__ == "__main__":
    main()
