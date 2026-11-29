# Pernyataan penggunaan AI generatif

(Perbarui setiap kali menggunakan AI. Semua kode harus dapat dijelaskan oleh pemilik proyek.)

| Alat | Tujuan | Bagian yang dibantu |
|---|---|---|
| Claude (Anthropic) | Diskusi pemilihan tema, perumusan masalah, dan pemilihan metode | Minggu 1: topik, arsitektur, metode rekomendasi |
| Claude (Anthropic) | Menyusun draf knowledge base dan kerangka proyek | data/*.json (draf karier, intent, data uji, skenario), struktur folder, stub modul, recommender.py, skrip validasi dan evaluasi |

| Claude (Anthropic) dengan pencarian web | Mencari sumber (O*NET, My Next Move, BLS OOH) dan menetapkan skor final atribut beserta alasannya | data/careers.json (skor_final, alasan, sumber), docs/skor_worksheet.csv, docs/sources.md |
| Claude (Anthropic) | Menulis dan menguji modul preprocessing, intent classifier, skrip kalibrasi/evaluasi, unit test, dan contoh latih tambahan | chatbot/preprocessing.py, chatbot/intent_classifier.py, evaluation/*, tests/*, data/intents.json (tambahan), data/validation_set.json |
| Claude (Anthropic) | Menulis dan menguji dialog manager, CLI demo, perbaikan keyword dan kalibrasi, serta contoh latih tambahan | chatbot/dialog_manager.py, tools/chat_cli.py, tests/test_dialog_manager.py, data/intents.json (revisi), docs/contoh_percakapan.md |
| Claude (Anthropic) | Menulis UI web (Flask, HTML, CSS, JavaScript), tes aplikasi, dan skrip tangkapan layar | app.py, templates/index.html, static/*, tests/test_app.py, tools/screenshots.py, docs/screenshots/* |
| Claude (Anthropic) | Menyusun skenario uji, runner, dan analisis hasil | evaluation/skenario_uji.json, evaluation/run_scenarios.py, tests/test_skenario.py, docs/tabel_skenario_uji.* |
| Claude (Anthropic) | Menganalisis penyebab kegagalan T03 dan T04, memperbaiki fuzzy matching, dan menulis alat serta laporan sebelum-sesudah | chatbot/preprocessing.py, chatbot/intent_classifier.py, evaluation/ukur_fuzzy.py, data/uji_typo.json, docs/perbaikan_fuzzy.md |
| Claude (Anthropic) | Merancang paket pengumpulan data uji dari teman (kartu situasi, pesan, impor, evaluator, tes) | data/uji_teman/*, evaluation/impor_uji_teman.py, evaluation/evaluasi_uji_teman.py, tools/buat_pesan_teman.py, tests/test_uji_teman.py |

Catatan: skor atribut, isi karier, dan contoh kalimat adalah draf yang wajib diverifikasi dan disesuaikan sendiri sebelum dilaporkan.
