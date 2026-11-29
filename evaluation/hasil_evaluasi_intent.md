# Hasil evaluasi intent (data uji)

Jumlah data uji: 52 | Accuracy: 0.846

> Catatan integritas: bila data uji ini sudah pernah dilihat kesalahannya dan model/keyword diperbaiki sesudahnya, angka ini TIDAK independen (optimistis). Gunakan data uji baru untuk klaim di laporan.

## Precision / recall / F1 per kelas
```
                      precision    recall  f1-score   support

        bahasa_tools       1.00      1.00      1.00         3
   bandingkan_karier       1.00      0.67      0.80         3
    belum_tahu_minat       1.00      1.00      1.00         3
            fallback       0.67      0.75      0.71         8
     gambaran_karier       0.25      0.33      0.29         3
         klarifikasi       0.00      0.00      0.00         2
    mulai_konsultasi       1.00      1.00      1.00         3
   portofolio_magang       1.00      1.00      1.00         3
       prospek_kerja       1.00      1.00      1.00         3
         reset_ulang       1.00      1.00      1.00         3
     roadmap_belajar       0.75      1.00      0.86         3
              sapaan       1.00      1.00      1.00         3
         sertifikasi       1.00      1.00      1.00         3
    skill_dibutuhkan       0.75      1.00      0.86         3
         tentang_bot       1.00      0.67      0.80         3
terima_kasih_penutup       1.00      1.00      1.00         3

            accuracy                           0.85        52
           macro avg       0.84      0.84      0.83        52
        weighted avg       0.84      0.85      0.84        52
```

## Confusion matrix (baris = diharapkan, kolom = prediksi)

| diharapkan \ prediksi | bahasa_tools | bandingkan_karier | belum_tahu_minat | fallback | gambaran_karier | klarifikasi | mulai_konsultasi | portofolio_magang | prospek_kerja | reset_ulang | roadmap_belajar | sapaan | sertifikasi | skill_dibutuhkan | tentang_bot | terima_kasih_penutup |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bahasa_tools | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bandingkan_karier | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| belum_tahu_minat | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fallback | 0 | 0 | 0 | 6 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gambaran_karier | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| klarifikasi | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| mulai_konsultasi | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| portofolio_magang | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prospek_kerja | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| reset_ulang | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| roadmap_belajar | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| sapaan | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| sertifikasi | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| skill_dibutuhkan | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| tentang_bot | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 |
| terima_kasih_penutup | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |

## Accuracy per jenis kalimat

- ambigu: 0/2 (0.00)
- di_luar_topik: 6/8 (0.75)
- normal: 21/23 (0.91)
- slang: 14/16 (0.88)
- typo: 3/3 (1.00)

## Kesalahan

- [normal] 'apa saja kemampuan chatbot ini' diharapkan=tentang_bot prediksi=skill_dibutuhkan | top: skill_dibutuhkan 0.77, tentang_bot 0.04, gambaran_karier 0.04
- [slang] 'backend developer tuh ngerjain apa aja' diharapkan=gambaran_karier prediksi=fallback | top: gambaran_karier 0.17, bahasa_tools 0.17, sertifikasi 0.15
- [normal] 'jelasin tentang karier qa tester' diharapkan=gambaran_karier prediksi=fallback | top: prospek_kerja 0.25, gambaran_karier 0.16, tentang_bot 0.14
- [slang] 'backend sama frontend lebih sulit yang mana' diharapkan=bandingkan_karier prediksi=fallback | top: bandingkan_karier 0.30, roadmap_belajar 0.12, belum_tahu_minat 0.07
- [di_luar_topik] 'cuaca di jakarta hari ini gimana' diharapkan=fallback prediksi=gambaran_karier | top: gambaran_karier 0.31, prospek_kerja 0.10, belum_tahu_minat 0.09
- [di_luar_topik] 'berapa kurs dolar hari ini' diharapkan=fallback prediksi=gambaran_karier | top: gambaran_karier 0.32, sapaan 0.00, tentang_bot 0.00
- [ambigu] 'da itu apa' diharapkan=klarifikasi prediksi=gambaran_karier | top: gambaran_karier 0.50, tentang_bot 0.22, bahasa_tools 0.06
- [ambigu] 'belajar dari mana ya' diharapkan=klarifikasi prediksi=roadmap_belajar | top: roadmap_belajar 0.83, bandingkan_karier 0.13, belum_tahu_minat 0.13