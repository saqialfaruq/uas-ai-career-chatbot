# Catatan sumber (diperbarui 2026-11-01)

Skor final 10 karier ditetapkan dari sumber di bawah. Alasan, sumber, dan tanggal akses per sel ada di `docs/skor_worksheet.csv` dan di `data/careers.json`.

## Sumber yang benar-benar dibaca (tanggal akses 1 November 2026)

| Sumber | URL | Jenis | Dipakai untuk |
|---|---|---|---|
| O*NET OnLine 15-1255.00 Web and Digital Interface Designers (Details) | https://www.onetonline.org/link/details/15-1255.00 | Primer, nilai numerik | UI/UX Designer |
| O*NET OnLine 15-1252.00 Software Developers (Summary) | https://www.onetonline.org/link/summary/15-1252.00 | Primer, urutan daftar | Backend, Mobile (turunan), sebagian Network/Cloud/DevOps |
| My Next Move / O*NET 15-1254.00 Web Developers | https://www.mynextmove.org/profile/bright/15-1254.00 | Primer, daftar ringkas | Frontend |
| My Next Move 15-1212.00 Information Security Analysts | https://www.mynextmove.org/profile/summary/15-1212.00 | Primer, daftar ringkas | Cybersecurity |
| WVU Careers: Information Security Analysts | https://www.static.wvu.edu/academics/careers/information-security-analysts | Sekunder (ringkasan O*NET) | Cybersecurity |
| BLS OOH: Data Scientists | https://www.bls.gov/ooh/math/data-scientists.htm | Primer | Data Scientist, Data Analyst (turunan) |
| O*NET 15-2051.00 Data Scientists | https://www.onetonline.org/link/summary/15-2051.00 | Primer (profil O*NET belum lengkap) | Data Scientist, Data Analyst |
| BLS OOH: Network and Computer Systems Administrators | https://www.bls.gov/ooh/computer-and-information-technology/network-and-computer-systems-administrators.htm | Primer, deskripsi umum | Network/Cloud/DevOps |
| BLS OOH: Software Developers, QA Analysts, and Testers | https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm | Primer | QA Tester, Backend |
| CareerFitter: Software QA Analysts and Testers | https://www.careerfitter.com/career-research/software-quality-assurance-analysts-&-testers | Sekunder (angka turunan O*NET) | QA Tester |
| BLS OOH: Computer Support Specialists | https://www.bls.gov/ooh/computer-and-information-technology/computer-support-specialists.htm | Primer | IT Support/SysAdmin |
| My Next Move 15-1232.00 Computer User Support Specialists | https://www.mynextmove.org/profile/bright/15-1232.00 | Primer, daftar ringkas | IT Support/SysAdmin |
| CareerFitter: Computer User Support Specialists | https://www.careerfitter.com/career-research/computer-user-support-specialists | Sekunder (angka turunan O*NET) | IT Support/SysAdmin |

## Tingkat bukti per karier

| Karier | Tingkat bukti | Catatan |
|---|---|---|
| UI/UX Designer | Kuat | Nilai numerik O*NET. Okupasi O*NET menggabungkan desain dan pengembangan antarmuka |
| Frontend, Backend, Cybersecurity, Data Scientist, QA, IT Support | Sedang | Daftar/urutan O*NET dan BLS tanpa angka (kecuali sumber sekunder) |
| Network/Cloud/DevOps | Rendah-sedang | Hanya deskripsi umum BLS; beberapa sel penilaian penulis |
| Mobile | Rendah | O*NET tidak punya okupasi mobile; diturunkan dari Software Developers |
| Data Analyst | Rendah | Diturunkan dari Data Scientists; belum membaca O*NET 15-2051.01 langsung |

Total 15 dari 80 sel bertanda `[PENILAIAN]` (penilaian penulis tanpa dukungan langsung sumber).

## Belum dikerjakan (tugasmu atau langkah berikutnya)

- Baca langsung: O*NET 15-1253.00 (QA), 15-1232.00 (IT Support), 15-1244.00 (Network and Computer Systems Administrators), 15-2051.01 (Business Intelligence Analysts), dan halaman Details 15-1254.00 serta 15-1212.00 untuk angka numerik.
- roadmap.sh belum dipakai untuk skor. Pakai untuk memverifikasi skill, tools, dan roadmap di `careers.json`.
- Analisis 3-5 lowongan Indonesia per karier untuk konteks lokal.
- Isi `data/careers.json` field skill, tools, roadmap, sertifikasi, prospek: masih draf belum diverifikasi.
- Batasan: O*NET dan BLS adalah data pasar kerja AS. BLS memproyeksikan okupasi network and computer systems administrators turun 4% pada 2025-2035 (AS); peran cloud/DevOps tidak diukur terpisah.

## Format daftar pustaka (contoh)

O*NET OnLine. (n.d.). *15-1255.00 - Web and Digital Interface Designers*. U.S. Department of Labor. https://www.onetonline.org/link/details/15-1255.00. Diakses 1 November 2026.

U.S. Bureau of Labor Statistics. (n.d.). *Data scientists*. Occupational Outlook Handbook. https://www.bls.gov/ooh/math/data-scientists.htm. Diakses 1 November 2026.
