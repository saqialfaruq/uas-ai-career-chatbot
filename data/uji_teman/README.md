# Pengumpulan data uji dari teman (data uji independen)

Tujuan: menutup kelemahan evaluasi terbesar, yaitu data latih dan data uji lama ditulis oleh orang yang sama (pembuat sistem). Kalimat dari teman memberi kesalahan ketik, singkatan, dan gaya bahasa yang alami.

## Isi folder
- `pesan_set_A.txt`, `pesan_set_B.txt`, `pesan_set_C.txt`: pesan siap kirim ke teman (tanpa label). Tiap set berisi 15 situasi, satu untuk setiap maksud, termasuk satu pertanyaan di luar topik.
- `kunci_label.json`: kunci jawaban. **Jangan dikirim ke teman.**
- `masuk/`: tempat menaruh balasan teman.
- `contoh_demo/`: data SINTETIS untuk menguji alur; bukan hasil.

## Langkah
1. Kirim `pesan_set_A.txt`, `pesan_set_B.txt`, dan `pesan_set_C.txt` ke **teman yang berbeda** (minimal 3 orang; satu orang cukup mengisi satu set). Target 30-50 kalimat: 3 set = 45 kalimat. Makin banyak teman makin baik; satu set boleh diisi beberapa orang.
2. Minta teman membalas langsung di chat dengan format `KODE: kalimat` (contoh: `A4: ...`). Jangan memberi contoh kalimat dan jangan menunjukkan balasan bot.
3. Salin balasan tiap teman ke satu berkas di `masuk/`, namanya `<penulis>_<SET>.txt` (misalnya `teman1_A.txt`, `teman2_B.txt`). Hapus data pribadi bila ada. **Jangan memperbaiki salah ketik.**
4. Impor: `python -m evaluation.impor_uji_teman` (menampilkan peringatan bila ada baris tidak terbaca, kartu kurang, atau kalimat identik dengan contoh latih).
5. Evaluasi: `python -m evaluation.evaluasi_uji_teman` (menulis `docs/hasil_uji_teman.md`).

## Aturan integritas (penting untuk laporan)
- **Set C tersegel.** Detail kesalahannya disembunyikan; hanya angka agregat yang tampil. Pakai Set C sebagai uji akhir yang kesalahannya belum pernah dilihat.
- Set A dan B boleh dipelajari kesalahannya untuk memperbaiki sistem. Bila sistem diperbaiki, catat hasil sebelum dan sesudah, dan nilai akhir dilaporkan dari Set C.
- Jangan menyetel ambang, kamus slang, atau contoh latih berdasarkan Set C. Jangan membuka detail Set C (`--buka-tersegel`) sebelum perbaikan selesai.
- Jangan mengedit kalimat teman (typo dibiarkan). Hanya hapus data pribadi.
- Laporkan apa adanya, termasuk jumlah teman, jumlah kalimat, dan interval kepercayaan. Sampel kecil menghasilkan interval lebar.

## Bahan kalimat untuk Bab IV
"Data uji independen dikumpulkan dari N responden (mahasiswa) dengan M kalimat. Responden menerima kartu situasi tanpa melihat data latih maupun keluaran sistem, dan diminta mengetik spontan seperti pada aplikasi percakapan. Sistem dievaluasi tanpa penyetelan apa pun menggunakan data ini; satu set (C) disegel hingga evaluasi akhir."
