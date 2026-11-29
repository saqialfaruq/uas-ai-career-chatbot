# Contoh percakapan (dihasilkan otomatis oleh tools/chat_cli.py --demo)

## Tanya jawab, konteks, dan slot filling

**Pengguna:** halo

**Bot** (mode: bebas):

> Halo! Aku asisten konsultasi karier IT. Kamu bisa bertanya soal karier IT atau mulai konsultasi untuk mendapat rekomendasi karier yang cocok.

**Pengguna:** skill buat backend apa

**Bot** (mode: bebas):

> Skill utama Backend Developer: Satu bahasa server (Python/Java/Node.js/PHP/Go), REST API, SQL dan NoSQL, Autentikasi dan otorisasi, Struktur data dan algoritma, Testing, Git
> 
> (Info ringkas untuk prototipe akademik; verifikasi ke sumber resmi.)

**Pengguna:** kalau frontend?

**Bot** (mode: bebas):

> Skill utama Frontend Developer: HTML, CSS, JavaScript, Responsive design, Framework UI (React/Vue), Git, Konsumsi REST API, Dasar aksesibilitas
> 
> (Info ringkas untuk prototipe akademik; verifikasi ke sumber resmi.)

**Pengguna:** roadmap belajar

**Bot** (mode: bebas):

> (Melanjutkan topik Frontend Developer.)
> Roadmap belajar Frontend Developer: 
> 1. HTML dan CSS dasar
> 2. JavaScript dasar sampai menengah
> 3. Git dan GitHub
> 4. Satu framework UI (React atau Vue)
> 5. Responsive design, aksesibilitas, dan konsumsi API
> 6. Proyek portofolio (landing page, dashboard)
> 
> (Info ringkas untuk prototipe akademik; verifikasi ke sumber resmi.)

**Pengguna:** bedanya frontend sama backend

**Bot** (mode: bebas):

> Frontend Developer: Membangun bagian aplikasi web yang dilihat dan digunakan langsung oleh pengguna: tata letak, interaksi, dan performa di browser.
> Backend Developer: Membangun logika bisnis, API, dan basis data di sisi server yang menjadi tulang punggung aplikasi.
> Perbedaan atribut terbesar (skor 0-5):
> - Visual-desain: Frontend Developer 3 vs Backend Developer 1
> - Logika pemrograman: Frontend Developer 4 vs Backend Developer 5
> - Matematika-statistik: Frontend Developer 2 vs Backend Developer 3
> 
> (Info ringkas untuk prototipe akademik; verifikasi ke sumber resmi.)

**Pengguna:** resep nasi goreng enak

**Bot** (mode: bebas):

> Maaf, aku belum mengerti maksudmu. Aku fokus pada konsultasi karier IT. Kamu bisa bertanya tentang skill, roadmap, tools, portofolio, atau ketik 'mulai konsultasi'.

## Konsultasi lengkap (persona: suka desain dan berdiskusi)

**Pengguna:** aku bingung mau ambil karier IT apa

**Bot** (mode: bebas):

> Tidak apa-apa, itu wajar. Coba mulai konsultasi: aku akan mengajukan pertanyaan ringan untuk membantu menggali kecenderunganmu. Mau mulai sekarang? (jawab 'ya' atau tekan tombol)

**Pengguna:** ya

**Bot** (mode: konsultasi):

> Oke, kita mulai konsultasi. Jawab dengan angka 1 sampai 5. Ketik 'ulang' kapan saja untuk membatalkan.
> 
> Pertanyaan 1 dari 8: Seberapa suka kamu menyusun logika dan memecahkan masalah dengan kode?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 2

**Bot** (mode: konsultasi):

> Pertanyaan 2 dari 8: Seberapa nyaman kamu dengan matematika dan statistik?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 1

**Bot** (mode: konsultasi):

> Pertanyaan 3 dari 8: Seberapa suka kamu mengatur tampilan, warna, dan pengalaman pengguna?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 5

**Bot** (mode: konsultasi):

> Pertanyaan 4 dari 8: Seberapa sabar kamu mencari kesalahan kecil atau bug?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 3

**Bot** (mode: konsultasi):

> Pertanyaan 5 dari 8: Seberapa nyaman kamu berdiskusi dan bekerja dengan banyak orang?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 4

**Bot** (mode: konsultasi):

> Pertanyaan 6 dari 8: Seberapa tertarik kamu pada keamanan sistem dan mencari celahnya?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 1

**Bot** (mode: konsultasi):

> Pertanyaan 7 dari 8: Seberapa tertarik kamu pada server, jaringan, dan perangkat?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 1

**Bot** (mode: konsultasi):

> Pertanyaan 8 dari 8: Seberapa suka kamu mengolah data dan mencari pola di dalamnya?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 2

**Bot** (mode: teks_bebas):

> Kalau mau, ceritakan dengan kalimatmu sendiri apa yang kamu suka (misalnya: 'aku suka bikin tampilan web'). Aku akan memakainya untuk menyesuaikan profilmu.
> (Ketik 'lewati' untuk melanjutkan tanpa bercerita.)

**Pengguna:** aku suka bikin desain di figma

**Bot** (mode: bebas):

> Dari ceritamu, aku menangkap minat: Visual-desain.
> 
> Rekomendasi karier untukmu:
> 1. UI/UX Designer (kecocokan 98%)
>    Atribut yang paling menyumbang: Visual-desain, Komunikasi-kolaborasi, Ketelitian (detail/debugging)
> 2. Mobile Developer (kecocokan 90%)
>    Atribut yang paling menyumbang: Visual-desain, Ketelitian (detail/debugging), Komunikasi-kolaborasi
> 3. Frontend Developer (kecocokan 90%)
>    Atribut yang paling menyumbang: Visual-desain, Ketelitian (detail/debugging), Komunikasi-kolaborasi
> 
> Skor adalah indeks kecocokan dari prototipe ini, bukan penilaian pasti. Tanyakan lanjutan, misalnya roadmap belajar atau skill untuk UI/UX Designer.

**Pengguna:** Roadmap belajar UI/UX Designer

**Bot** (mode: bebas):

> Roadmap belajar UI/UX Designer: 
> 1. Prinsip desain visual dan tipografi
> 2. Dasar UX (user research, user flow, information architecture)
> 3. Wireframe dan prototipe di Figma
> 4. Design system dan komponen
> 5. Usability testing dan iterasi
> 6. Studi kasus portofolio dari masalah nyata
> 
> (Info ringkas untuk prototipe akademik; verifikasi ke sumber resmi.)

## Konsultasi dengan pertanyaan pembeda

**Pengguna:** mulai konsultasi

**Bot** (mode: konsultasi):

> Oke, kita mulai konsultasi. Jawab dengan angka 1 sampai 5. Ketik 'ulang' kapan saja untuk membatalkan.
> 
> Pertanyaan 1 dari 8: Seberapa suka kamu menyusun logika dan memecahkan masalah dengan kode?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 4

**Bot** (mode: konsultasi):

> Pertanyaan 2 dari 8: Seberapa nyaman kamu dengan matematika dan statistik?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 1

**Bot** (mode: konsultasi):

> Pertanyaan 3 dari 8: Seberapa suka kamu mengatur tampilan, warna, dan pengalaman pengguna?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 3

**Bot** (mode: konsultasi):

> Pertanyaan 4 dari 8: Seberapa sabar kamu mencari kesalahan kecil atau bug?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 3

**Bot** (mode: konsultasi):

> Pertanyaan 5 dari 8: Seberapa nyaman kamu berdiskusi dan bekerja dengan banyak orang?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 2

**Bot** (mode: konsultasi):

> Pertanyaan 6 dari 8: Seberapa tertarik kamu pada keamanan sistem dan mencari celahnya?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 1

**Bot** (mode: konsultasi):

> Pertanyaan 7 dari 8: Seberapa tertarik kamu pada server, jaringan, dan perangkat?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 1

**Bot** (mode: konsultasi):

> Pertanyaan 8 dari 8: Seberapa suka kamu mengolah data dan mencari pola di dalamnya?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 2

**Bot** (mode: teks_bebas):

> Kalau mau, ceritakan dengan kalimatmu sendiri apa yang kamu suka (misalnya: 'aku suka bikin tampilan web'). Aku akan memakainya untuk menyesuaikan profilmu.
> (Ketik 'lewati' untuk melanjutkan tanpa bercerita.)

**Pengguna:** lewati

**Bot** (mode: pembeda):

> Beberapa karier skornya hampir sama (Mobile Developer, Frontend Developer). Satu pertanyaan lagi supaya lebih jelas:
> Kamu lebih tertarik membuat aplikasi yang dibuka di browser (web) atau aplikasi yang dipasang di HP?
> 1. Web (browser)
> 2. Aplikasi HP

**Pengguna:** 2

**Bot** (mode: bebas):

> Oke, dicatat: Aplikasi HP.
> 
> Rekomendasi karier untukmu:
> 1. Mobile Developer (kecocokan 100%)
>    Atribut yang paling menyumbang: Logika pemrograman, Ketelitian (detail/debugging), Visual-desain
> 2. Frontend Developer (kecocokan 97%)
>    Atribut yang paling menyumbang: Logika pemrograman, Ketelitian (detail/debugging), Visual-desain
> 3. UI/UX Designer (kecocokan 94%)
>    Atribut yang paling menyumbang: Visual-desain, Logika pemrograman, Ketelitian (detail/debugging)
> 
> Skor adalah indeks kecocokan dari prototipe ini, bukan penilaian pasti. Tanyakan lanjutan, misalnya roadmap belajar atau skill untuk Mobile Developer.

## Validasi input dan reset

**Pengguna:** mulai konsultasi

**Bot** (mode: konsultasi):

> Oke, kita mulai konsultasi. Jawab dengan angka 1 sampai 5. Ketik 'ulang' kapan saja untuk membatalkan.
> 
> Pertanyaan 1 dari 8: Seberapa suka kamu menyusun logika dan memecahkan masalah dengan kode?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** tujuh

**Bot** (mode: konsultasi):

> Jawab dengan angka 1 sampai 5, atau ketik 'ulang' untuk membatalkan.
> 
> Pertanyaan 1 dari 8: Seberapa suka kamu menyusun logika dan memecahkan masalah dengan kode?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 7

**Bot** (mode: konsultasi):

> Nilai harus antara 1 dan 5.
> 
> Pertanyaan 1 dari 8: Seberapa suka kamu menyusun logika dan memecahkan masalah dengan kode?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** 4

**Bot** (mode: konsultasi):

> Pertanyaan 2 dari 8: Seberapa nyaman kamu dengan matematika dan statistik?
> (Skala: 1 = sama sekali tidak, 5 = sangat suka)

**Pengguna:** ulang

**Bot** (mode: bebas):

> Sesi direset. Kamu bisa memulai konsultasi atau bertanya tentang karier IT.
