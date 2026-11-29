# Catatan desain (bahan Bab III dan Bab IV)

## Keputusan
- Cakupan: karier/peran IT untuk mahasiswa TI.
- Intent recognition: TF-IDF + cosine similarity, dipadukan keyword rule dan fuzzy matching untuk typo.
- Rekomendasi: cosine similarity antara vektor profil pengguna (8 atribut, skala 1-5) dan vektor karier (skala 0-5).
- Penjelasan: kontribusi tiap atribut terhadap skor, ditampilkan sebagai alasan.

## Keterbatasan yang ditemukan pada draf (bahan analisis keterbatasan)
1. Cosine membandingkan arah, bukan besar nilai: jawaban seragam (semua 1 atau semua 3) menghasilkan skor identik. Penanganan: penjaga simpangan baku (`MIN_ANSWER_STD`).
2. Beberapa karier punya vektor sangat mirip (Frontend-Mobile 0,972; Network/Cloud-IT Support 0,963; Data Analyst-Data Scientist 0,958). Penanganan: pertanyaan pembeda (`data/differentiators.json`).
3. Bonus pembeda dapat membuat skor melebihi 1,0 (skor adalah skor peringkat, bukan persentase murni). Putuskan apakah ditampilkan sebagai persen atau dinormalisasi.
4. Skor atribut bersifat penilaian ahli yang subjektif; perlu validasi independen.
5. Hasil skenario persona (evaluation/) adalah uji awal: personanya ditulis oleh pembuat sistem, jadi belum membuktikan akurasi. Validasi dengan persona dari orang lain.

## Nilai ambang awal
Lihat `chatbot/config.py`. Semua tentatif sampai dikalibrasi pada Minggu 3.

# Modul preprocessing dan intent classifier (Minggu 2)

## Pipeline
1. Preprocessing (`chatbot/preprocessing.py`): case folding, normalisasi frasa, pembersihan simbol, tokenisasi, normalisasi slang, masking nama karier, stopword, stemming (PySastrawi). Semua kamus ada di `data/preprocessing_resources.json`.
2. Intent classifier (`chatbot/intent_classifier.py`): TF-IDF (unigram+bigram) + cosine nearest-example, skor keyword, koreksi typo dengan rapidfuzz. Skor akhir = 0,5 cosine + 0,5 keyword (satu keyword cocok sudah skor penuh). Keputusan: skor < 0,30 -> fallback; selisih #1-#2 < 0,08 -> klarifikasi. (Konfigurasi akhir setelah iterasi 2; lihat di bawah.)
3. Keluaran selalu memuat top-3 kandidat, skor cosine, keyword cocok, contoh terdekat, koreksi typo, dan karier terdeteksi (untuk panel penjelasan AI).

## Temuan selama pengembangan (bahan Bab IV)
- Validasi leave-one-out (LOO) awal hanya 0,44 top-1 karena nama karier mendominasi kemiripan TF-IDF. Keyword rule menaikkannya ke 0,71. **Masking nama karier** menjadi token `karierx` menaikkan ke 0,815. Setelah contoh latih ditambah (130 -> 192), LOO top-1 = 0,833.
- Fuzzy matching pada cutoff 80 salah mengoreksi 'resep' menjadi 'reset' (rasio tepat 80,0). Dipilih cutoff 85; 'haloo' (88,9) tetap dikoreksi.
- Sastrawi dapat over-stemming ('dikuasai' -> 'asai', 'jaringan' -> 'jaring'). Efeknya kecil karena data latih dan masukan distem dengan cara yang sama.

## Protokol kalibrasi (anti-kebocoran)
Ambang dan bobot dikalibrasi hanya dengan LOO pada data latih dan `data/validation_set.json` (20 kalimat di luar topik) lewat `evaluation/calibrate_intents.py`. Data uji tidak dipakai untuk menyetel apa pun. Hasil kalibrasi pada konfigurasi terpilih: LOO top-1 0,833; diterima benar 0,562; diterima salah 0,042; ditolak/klarifikasi 0,396; kalimat OOD validasi ditolak 17/20.

## Hasil data uji pertama (baseline, 52 kalimat, `evaluation/hasil_evaluasi_intent.md`)
Accuracy 0,750. Typo 3/3, slang 12/16, normal 18/23, di luar topik 6/8, ambigu 0/2.
Analisis kesalahan:
1. **Terlalu konservatif:** 7 kalimat yang top-1-nya benar ditolak sebagai fallback karena skor 0,41-0,49 (di bawah ambang 0,50). Trade-off ambang: menolak OOD vs menerima kalimat baru. Penyebab dasar: contoh latih per intent masih sedikit dan ditulis oleh satu penulis.
2. **Keyword generik:** 'siapa' (tentang_bot) dan 'tugas' (gambaran_karier) membuat 'siapa presiden pertama indonesia' dan 'bantuin kerjain tugas matematika diskrit' diterima sebagai intent salah. Ambiguitas leksikal.
3. **Dua jenis 'ambigu' yang berbeda:** 'da itu apa' dan 'belajar dari mana ya' diklasifikasikan ke intent masuk akal (gambaran_karier, roadmap_belajar), tetapi karier tidak jelas. Itu seharusnya ditangani dialog manager (entitas karier kosong -> tanya balik), bukan oleh ambang klasifikasi. Label uji 'klarifikasi' perlu dibedakan antara ambigu intent dan entitas kosong.
4. **Kelas tentang_bot** F1 0,00 (3 kalimat): fraksi 'apa' mendominasi dan contoh latihnya hanya 15.

## Catatan integritas evaluasi
Data latih dan data uji ditulis oleh pihak yang sama sehingga hasilnya cenderung optimistis. Data uji pertama sudah dilihat kesalahannya, jadi bila model diperbaiki, evaluasi ulang harus memakai data uji BARU (idealnya 30-50 kalimat dari teman atau pengguna nyata, bukan dari penulis sistem).


## Iterasi 2: perbaikan sebelum dialog manager
Dipicu demo dialog: 'skill buat backend apa' salah dijawab sebagai gambaran karier dan 'skill backend' ditolak sebagai fallback. Langkah yang diambil (semua divalidasi dengan LOO dan data validasi, bukan skor data uji):
1. **Keyword rusak oleh stopword:** keyword 'apa itu' berubah menjadi 'apa' setelah 'itu' dihapus sebagai stopword, sehingga hampir semua kalimat tanya cocok. 'itu' dikeluarkan dari daftar stopword (pola 'X itu apa').
2. **Kueri pendek:** contoh latih bentuk pendek ('skill backend', 'roadmap devops') ditambahkan (192 -> 220 contoh).
3. **Keyword generik dipangkas** lewat analisis kekhususan (kecocokan dalam intent vs intent lain vs kalimat di luar topik): siapa, bot, rekomendasi, cocok, kerjanya, jelaskan, dibutuhkan, laku, dipelajari, mulai dari, aplikasi, ujian. 'tugasnya' juga dihapus karena bermakna ganda; masalah itu pertama terlihat pada evaluasi data uji pertama (transparansi).
4. **Kalibrasi ulang:** KEYWORD_WEIGHT 0,5; KEYWORD_SATURATION 1; INTENT_THRESHOLD 0,30; AMBIGUITY_MARGIN_INTENT 0,08; FUZZY_CUTOFF 85.

Metrik LOO akhir (220 contoh): top-1 0,927; diterima benar 0,845; diterima salah 0,023; ditolak/klarifikasi 0,132. Kalimat di luar topik (validasi) ditolak 19/20. Satu kalimat lolos: 'berapa jarak jakarta ke bandung' dikoreksi fuzzy 'bandung' -> 'banding' (rasio 85,7) lalu dikenali sebagai bandingkan_karier. Ini keterbatasan koreksi fuzzy pada kata yang mirip secara ejaan; cutoff 90 menolak kalimat itu tetapi gagal mengoreksi 'haloo' (88,9).
Accuracy data uji setelah iterasi 2 adalah 0,846 (sebelumnya 0,750), TETAPI angka ini tidak independen karena kesalahan data uji sudah dilihat sebelum perbaikan. Jangan dikutip sebagai performa akhir; gunakan data uji baru.
Catatan: kalimat di luar topik pada validation_set.json dipakai untuk kalibrasi dan pemangkasan keyword, sehingga angka 19/20 juga optimistis.

# Dialog manager (Minggu 2)
`chatbot/dialog_manager.py`: state machine dengan mode bebas, konsultasi, teks_bebas, dan pembeda. Seluruh status sesi dalam satu dict (`new_session()`), sehingga mudah disimpan di server dan diuji tanpa UI.
Fitur:
- Konsultasi 8 pertanyaan berskala 1-5 dengan validasi (angka di luar rentang, teks bukan angka, kosong, terlalu panjang) dan jawaban kata skala ('suka', 'sangat suka').
- Teks bebas opsional: kata kunci dipetakan ke atribut (+1 per kata kunci, maksimum +2 per atribut, nilai dibatasi 5).
- Pertanyaan pembeda bila kandidat teratas selisihnya kecil (`recommender.py`), dengan pencocokan pilihan lewat angka atau kemiripan label.
- Slot filling: intent yang butuh karier tetapi tidak menyebutnya membuat bot bertanya balik, lalu melengkapi jawaban saat pengguna menyebut karier.
- Memori konteks: 'kalau frontend?' memakai intent entitas sebelumnya; intent tanpa karier memakai karier terakhir yang dibahas.
- Klarifikasi bila dua intent teratas terlalu dekat; konfirmasi 'ya' setelah tawaran konsultasi; reset kapan saja ('ulang', 'reset', 'batal').
- Keluaran selalu memuat `penjelasan` (top-3 intent, skor, keyword cocok, koreksi typo, karier terdeteksi, alasan keputusan, atau vektor pengguna dan alasan rekomendasi) untuk panel penjelasan AI.
Keterbatasan: sesi hanya di memori (belum persisten); maksimal 3 karier dijawab sekaligus; deteksi persetujuan dan reset berbasis daftar kata sederhana; kueri multi-intent dalam satu kalimat belum ditangani; skor kecocokan ditampilkan sebagai persen yang dibatasi 100% (bonus pembeda dapat melebihi 1,0 secara internal).


# Antarmuka web (Minggu 2)
Berkas: `app.py` (Flask), `templates/index.html`, `static/css/style.css`, `static/js/app.js`. Tanpa framework JavaScript dan tanpa langkah build; seluruh teks pengguna disisipkan lewat `textContent` (tanpa `innerHTML`), dan CSP membatasi skrip ke asal sendiri.

## Arah desain (permintaan: biru soft, modern)
- Subjek dan tugas utama: mahasiswa TI memilih karier lewat percakapan, dan dosen perlu melihat proses AI-nya. Unsur yang diutamakan adalah **peta minat** (radar 8 atribut): profil pengguna terbentuk saat menjawab, lalu dibandingkan dengan vektor karier teratas. Ini visualisasi langsung dari metode cosine similarity. Unsur lain sengaja dibuat tenang.
- Palet (nama = peran): mist #EEF4FF (latar), paper #FFFFFF (pesan), tide #E6EFFD (panel penjelasan), sky #5B9BFF (aksen lembut), blue #2F6BDB (aksi dan profil pengguna), ink #16305C (teks biru-navy, bukan hitam). Amber hanya untuk peringatan.
- Tipografi: Plus Jakarta Sans (keluarga tunggal, bobot 400-700); JetBrains Mono hanya untuk token teks yang memang data teknis. Panjang baris dibatasi sekitar 70 karakter.
- Hierarki: kartu rekomendasi peringkat 1 diberi penekanan (batang kiri, ukuran lebih besar), peringkat 2 dan 3 lebih tenang. Langkah di beranda diberi nomor karena memang berurutan. Gerak hanya pada respons aksi (radar bergerak ke nilai baru, indikator mengetik) dan dimatikan bila pengguna memilih reduced motion.

## Komponen
Beranda dengan ajakan mulai dan contoh pertanyaan; percakapan dengan tombol skala 1-5, indikator kemajuan, pilihan cepat, dan validasi input (kosong, lebih dari 300 karakter); kartu rekomendasi; kartu perbandingan dua karier; panel penjelasan AI (peta minat, langkah preprocessing, top-3 intent dengan skor, koreksi typo, keputusan bot, JSON mentah); dialog petunjuk; tombol Mulai ulang.

## API
`GET /` halaman; `GET /api/info` konfigurasi UI; `POST /api/chat` `{"pesan": "..."}`; `POST /api/reset`; `GET /api/health`. Respons memuat `jawaban`, `opsi`, `mode`, `penjelasan`, `kartu` (bila ada), `progress`, `konteks`. Sesi per pengunjung disimpan di memori server (maksimum 500, yang terlama dibuang).

## Pengujian antarmuka
- Tes otomatis (`tests/test_app.py`): halaman, header keamanan, info, alur chat dan progress, urutan peringkat, kartu, validasi, reset, isolasi sesi, 404 dan 405.
- Tangkapan layar otomatis dengan Chromium headless (`tools/screenshots.py`, hasil di `docs/screenshots/`), desktop 1440x900 dan mobile 390x844. Dari tinjauan ditemukan dan diperbaiki: pesan terakhir terpotong oleh pilihan cepat, urutan overlay radar mengikuti abjad (bukan peringkat), label kartu perbandingan meluber, header dan bubble meluber pada layar sempit.
- Pengujian aksesibilitas hanya dasar: skip link, label, `aria-live` pada percakapan, fokus terlihat, teks alternatif radar, tabel angka radar. Belum diuji dengan pembaca layar.

## Keterbatasan antarmuka
Font Google dimuat dari internet (tanpa koneksi memakai font sistem). Belum ada mode gelap. Sesi hilang saat server restart. Panel penjelasan di layar sempit berupa lembar bawah yang dibuka lewat tombol Panel AI. Pengujian visual dilakukan hanya di Chromium.


# Pengujian skenario (syarat tugas: minimal 5 skenario)
Tabel lengkap: `docs/tabel_skenario_uji.md` dan `.csv` (dihasilkan oleh `python -m evaluation.run_scenarios` dari `evaluation/skenario_uji.json`). Ada 19 skenario dalam tiga kelompok: A tanya-jawab (T01-T10), B konsultasi dan rekomendasi (T11-T15), C validasi dan alur (T16-T19).
Metode: hasil yang diharapkan ditulis sebelum sistem dijalankan; hasil aktual diambil dari eksekusi chatbot sebenarnya; analisis ditulis setelah hasil dibaca. Tes `tests/test_skenario.py` memastikan status tidak berubah diam-diam dari analisis yang tertulis.
Hasil awal: 17 dari 19 sesuai. Dua kegagalan sistem: T03 (singkatan 'blajar' tidak dikoreksi karena fuzzy memakai hasil stem) dan T04 (typo 'frontnd' pada nama karier tidak dikenali karena masking memakai pencocokan alias persis). Keduanya diperbaiki pada iterasi 3 (di bawah); hasil sekarang 19 dari 19. Kondisi sebelum perbaikan diarsipkan di `docs/arsip/`.
Catatan integritas: dua cek (T04 dan T16) direvisi setelah melihat hasil (T04 terlalu longgar sehingga sempat lolos keliru; T16 terlalu spesifik pada kalimat pesan). Revisi dicatat pada field `catatan_revisi_cek` di JSON. Persona konsultasi (T11-T15) ditulis oleh pembuat sistem sehingga menguji kewajaran, bukan akurasi.


# Iterasi 3: fuzzy matching yang lebih cerdas
Rincian lengkap, tabel sebelum-sesudah, dan analisis ada di `docs/perbaikan_fuzzy.md` (bahan Bab IV). Ringkasan: koreksi typo dua tingkat (kata sebelum stemming, stem sebagai cadangan dengan cutoff 90), koreksi typo nama karier satu kata saat masking, dan aturan pengaman (panjang minimal 6 huruf untuk nama karier, selisih panjang maksimal 2, huruf pertama sama). Hasil: skenario uji 17/19 menjadi 19/19; uji typo tambahan (24 kalimat) 15/24 menjadi 22/24; kalimat kontrol 4/4 tetap; LOO tidak berubah; kalimat di luar topik ditolak 19/20 menjadi 20/20 (optimistis). Keterbatasan tersisa: singkatan pendek ('devop') dan typo pada alias dua kata ('data scienctist'). Diukur ulang dengan `python -m evaluation.ukur_fuzzy`.


# Data uji independen dari teman (protokol)
Latar: data latih dan data uji lama ditulis oleh pembuat sistem, sehingga hasilnya optimistis. Paket pengumpulan ada di `data/uji_teman/` (README berisi langkah dan aturan).
Rancangan: 45 kartu situasi dalam tiga set (A, B, C), tiap set berisi 15 kartu (satu per maksud, termasuk satu di luar topik). Responden mengetik satu kalimat spontan per kartu tanpa melihat data latih atau keluaran sistem; label diketahui dari kartu sehingga tidak perlu pelabelan manual. Teks kartu diperiksa otomatis agar tidak memuat frasa dari contoh latih (satu frasa 'ulang dari awal' ditemukan dan diganti).
Integritas: set C disegel; detail kesalahan dan kata di luar kosakata untuk set C tidak ditampilkan oleh evaluator kecuali dengan `--buka-tersegel`. Kalimat tidak boleh dikoreksi. Evaluasi akhir dilaporkan dari set C; set A dan B boleh dipakai untuk diagnosis dan perbaikan, dengan pelaporan sebelum dan sesudah. Laporan menyertakan interval kepercayaan Wilson 95% karena sampel kecil.
Status: alur impor dan evaluasi sudah diuji dengan data demo sintetis (bukan hasil); data teman yang sebenarnya belum dikumpulkan.
Keterbatasan: kartu situasi ditulis pembuat sistem sehingga cakupan topik tetap pada 15 jenis maksud; label berasal dari kartu, bukan dari niat responden yang sebenarnya; responden mungkin menyalin kata dari kartu (mis. nama karier).
