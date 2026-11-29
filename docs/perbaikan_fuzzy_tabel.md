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
