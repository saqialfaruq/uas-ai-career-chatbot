# Perbaikan setelah pengujian: pencocokan fuzzy yang lebih cerdas (bahan Bab IV)

## 1. Latar belakang
Pengujian skenario awal (`docs/arsip/tabel_skenario_uji_sebelum_perbaikan_fuzzy.md`) menghasilkan 17 dari 19 skenario sesuai. Dua skenario gagal karena kesalahan ketik: T03 ("gmn caranya blajar ui ux dr nol", bot jatuh ke fallback) dan T04 ("prospek karir frontnd gimana", bot tidak mengenali karier sehingga bertanya balik).

## 2. Analisis penyebab
- **T03:** koreksi typo awal bekerja pada hasil stemming. Kata "blajar" distem menjadi "blajar", sedangkan kosakata latih memuat stem "ajar" (dari "belajar"). Rasio kemiripan "blajar" dengan "ajar" hanya 80, di bawah cutoff 85, sehingga tidak dikoreksi. Skor intent akhir 0,22 (di bawah ambang 0,30).
- **T04:** nama karier diganti token netral `karierx` (masking) sebelum koreksi typo. Masking memakai pencocokan alias yang persis, dan koreksi fuzzy hanya berlaku pada kosakata setelah masking, yang tidak memuat nama karier. "frontnd" lolos sebagai kata biasa.
- **Temuan tambahan dari validasi sebelumnya:** pada tingkat stem, "bandung" (85,7) salah dikoreksi menjadi "banding" sehingga kalimat di luar topik masuk sebagai intent bandingkan_karier.

## 3. Perbaikan yang diterapkan
1. **Koreksi tingkat kata sebelum stemming.** Kata yang tidak dikenal dibandingkan dengan kosakata bentuk asli data latih (setelah normalisasi slang dan stopword), bukan dengan stem. Cutoff 85.
2. **Koreksi tingkat stem dipertahankan sebagai cadangan, tetapi lebih ketat** (cutoff 90 dari 85), karena stem yang pendek membuat rasio mudah membengkak.
3. **Koreksi typo nama karier saat masking.** Alias satu kata dicocokkan secara fuzzy (rasio minimal 85).
4. **Aturan pengaman bersama** agar kata biasa tidak ikut terkoreksi: panjang token dan alias minimal 6 huruf (untuk nama karier), selisih panjang paling banyak 2, huruf pertama harus sama, dan token yang sudah menjadi bagian alias, stopword, atau slang tidak disentuh.
Semua koreksi dicatat dan ditampilkan pada panel penjelasan AI.

## 4. Metode evaluasi sebelum dan sesudah
Kondisi sebelum perbaikan direkam lebih dulu (`evaluation/hasil_fuzzy_sebelum.json`), lalu kode diubah, lalu alat yang sama dijalankan lagi (`hasil_fuzzy_sesudah.json`): `python -m evaluation.ukur_fuzzy --simpan sebelum|sesudah` dan `--bandingkan`.
Pengukuran: (a) uji typo tambahan 24 kalimat (`data/uji_typo.json`), ditulis sebelum perbaikan dan tidak dipakai untuk menyetel apa pun; (b) validasi leave-one-out pada data latih (220 contoh); (c) 20 kalimat di luar topik (validasi); (d) data uji intent 52 kalimat; (e) 19 skenario uji. Setelah perbaikan dilakukan audit terhadap 337 kalimat dari seluruh korpus untuk mencari koreksi yang salah.

## 5. Hasil
## Ringkasan metrik sebelum dan sesudah

| Metrik | Sebelum | Sesudah |
|---|---|---|
| Uji typo tambahan, benar (intent dan karier) | 15/24 | 22/24 |
| - typo_karier | 0/6 | 5/6 |
| - typo_intent | 6/7 | 7/7 |
| - typo_alias_dua_kata | 0/1 | 0/1 |
| - singkatan | 2/2 | 2/2 |
| - kontrol | 4/4 | 4/4 |
| - ood_mirip | 3/4 | 4/4 |
| Validasi LOO: top-1 | 92,7% | 92,7% |
| Validasi LOO: diterima benar | 84,5% | 84,5% |
| Validasi LOO: diterima salah | 2,3% | 2,3% |
| Kalimat di luar topik ditolak (validasi) | 19/20 | 20/20 |
| Data uji intent (tidak independen) | 44/52 | 44/52 |
| Skenario uji sesuai | 17/19 | 19/19 |

## Skenario yang berubah status

| ID | Sebelum | Sesudah |
|---|---|---|
| T03 | TIDAK SESUAI | SESUAI |
| T04 | TIDAK SESUAI | SESUAI |

## Rincian uji typo tambahan (kalimat per kalimat)

| Kalimat | Jenis | Diharapkan | Sebelum | Sesudah |
|---|---|---|---|---|
| prospek frontnd developer gimana | typo_karier | prospek_kerja frontend | salah (prospek_kerja; -) | benar (prospek_kerja; frontend) |
| skill buat backnd apa | typo_karier | skill_dibutuhkan backend | salah (skill_dibutuhkan; -) | benar (skill_dibutuhkan; backend) |
| roadmap belajar cybersecuriti | typo_karier | roadmap_belajar cybersecurity | salah (roadmap_belajar; -) | benar (roadmap_belajar; cybersecurity) |
| portofolio untuk frontnd | typo_karier | portofolio_magang frontend | salah (portofolio_magang; -) | benar (portofolio_magang; frontend) |
| bedanya backend sama frontnd | typo_karier | bandingkan_karier backend,frontend | salah (bandingkan_karier; backend) | benar (bandingkan_karier; backend,frontend) |
| tools buat devop apa | typo_karier | bahasa_tools network_cloud_devops | salah (bahasa_tools; -) | salah (bahasa_tools; -) |
| gmn caranya blajar backend dr nol | typo_intent | roadmap_belajar backend | salah (fallback; backend) | benar (roadmap_belajar; backend) |
| skil apa yg dibutuhkan frontend | typo_intent | skill_dibutuhkan frontend | benar (skill_dibutuhkan; frontend) | benar (skill_dibutuhkan; frontend) |
| prospk kerja data analyst | typo_intent | prospek_kerja data_analyst | benar (prospek_kerja; data_analyst) | benar (prospek_kerja; data_analyst) |
| sertifkasi untuk it support | typo_intent | sertifikasi it_support_sysadmin | benar (sertifikasi; it_support_sysadmin) | benar (sertifikasi; it_support_sysadmin) |
| porotofolio ui ux gimana | typo_intent | portofolio_magang uiux | benar (portofolio_magang; uiux) | benar (portofolio_magang; uiux) |
| rodmap devops dong | typo_intent | roadmap_belajar network_cloud_devops | benar (roadmap_belajar; network_cloud_devops) | benar (roadmap_belajar; network_cloud_devops) |
| mulai konsultsi | typo_intent | mulai_konsultasi - | benar (mulai_konsultasi; -) | benar (mulai_konsultasi; -) |
| prospek data scienctist | typo_alias_dua_kata | prospek_kerja data_scientist | salah (prospek_kerja; -) | salah (prospek_kerja; -) |
| gmn cara belajar ui ux | singkatan | roadmap_belajar uiux | benar (roadmap_belajar; uiux) | benar (roadmap_belajar; uiux) |
| skill utk jadi qa tester apa | singkatan | skill_dibutuhkan qa_tester | benar (skill_dibutuhkan; qa_tester) | benar (skill_dibutuhkan; qa_tester) |
| prospek frontend developer gimana | kontrol | prospek_kerja frontend | benar (prospek_kerja; frontend) | benar (prospek_kerja; frontend) |
| skill buat backend apa | kontrol | skill_dibutuhkan backend | benar (skill_dibutuhkan; backend) | benar (skill_dibutuhkan; backend) |
| bedanya data analyst sama data scientist | kontrol | bandingkan_karier data_analyst,data_scientist | benar (bandingkan_karier; data_analyst,data_scientist) | benar (bandingkan_karier; data_analyst,data_scientist) |
| roadmap belajar cybersecurity | kontrol | roadmap_belajar cybersecurity | benar (roadmap_belajar; cybersecurity) | benar (roadmap_belajar; cybersecurity) |
| berapa jarak jakarta ke bandung | ood_mirip | fallback - | salah (bandingkan_karier; -) | benar (fallback; -) |
| harga mobil bekas berapa | ood_mirip | fallback - | benar (fallback; -) | benar (fallback; -) |
| resep nasi goreng enak | ood_mirip | fallback - | benar (fallback; -) | benar (fallback; -) |
| kapan konser berikutnya | ood_mirip | fallback - | benar (fallback; -) | benar (fallback; -) |

Audit koreksi: dari 337 kalimat, 16 kalimat terkena koreksi fuzzy dan seluruhnya koreksi yang sah ('frontnd', 'backnd', 'cybersecuriti', 'blajar', 'skil', 'prospk', 'sertifkasi', 'porotofolio', 'rodmap', 'konsultsi', 'haloo', 'sebenernya'). Tidak ditemukan koreksi yang keliru.

## 6. Analisis
- **Kegagalan T03 dan T04 teratasi.** Skenario sesuai naik dari 17 menjadi 19 dari 19. Pada uji typo tambahan, typo nama karier membaik dari 0 menjadi 5 dari 6 dan total benar dari 15 menjadi 22 dari 24.
- **Tidak ada kemunduran terukur.** Kalimat kontrol tanpa typo tetap 4 dari 4; metrik validasi leave-one-out tidak berubah (top-1 92,7%; diterima benar 84,5%; diterima salah 2,3%), seperti yang diharapkan karena kalimat latih tidak mengandung typo.
- **Kesalahan koreksi berkurang.** "bandung" tidak lagi dikoreksi menjadi "banding"; "mobil" tidak menjadi "mobile". Penolakan kalimat di luar topik pada validasi naik dari 19 menjadi 20 dari 20. Catatan: kelolosan "bandung" memang dijadikan sasaran perbaikan, dan set validasi itu sebelumnya sudah dipakai untuk kalibrasi, sehingga angka 20/20 bersifat optimistis.
- **Data uji intent tidak berubah (44 dari 52)** karena kalimat typo pada set itu sudah tertangani sebelumnya. Angka ini juga tidak independen (kesalahannya sudah dilihat sebelum iterasi sebelumnya).
- **Typo pada kata penanda intent sebelumnya sudah cukup baik.** Enam dari tujuh kalimat typo-intent sudah benar sebelum perbaikan (kemungkinan karena koreksi tingkat stem sudah memadai untuk typo tersebut; penyebab pastinya tidak diuji terpisah); satu kasus yang gagal (T03) kini benar. Peningkatan terbesar ada pada typo nama karier.

## 7. Keterbatasan yang masih ada
1. **Singkatan pendek** seperti "devop" (5 huruf) tidak dikoreksi: batas 6 huruf sengaja dipertahankan agar "mobil" (kendaraan) tidak dianggap "mobile". Ini kompromi presisi dan cakupan.
2. **Alias dua kata** ("data scientist", "ui ux designer") tidak dikoreksi; "prospek data scienctist" tetap salah.
3. Koreksi bergantung pada kosakata latih: kata yang tidak pernah muncul di contoh latih tidak punya kandidat koreksi.
4. Uji typo tambahan hanya 24 kalimat dan ditulis oleh pembuat sistem, sehingga hasilnya menunjukkan arah, bukan akurasi umum. Evaluasi yang lebih kuat membutuhkan kalimat dari pengguna lain.

## 8. Saran
Kumpulkan 30-50 kalimat dari teman (dengan kesalahan ketik alami) sebagai data uji baru dan jalankan kembali; pertimbangkan koreksi alias dua kata dan daftar singkatan umum bila hasil uji baru menunjukkan pola kesalahan itu.
