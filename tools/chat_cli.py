"""Antarmuka terminal untuk mencoba dialog manager tanpa UI web.

  python tools/chat_cli.py            # mode interaktif
  python tools/chat_cli.py --explain  # tampilkan juga penjelasan AI (top-3 intent, skor, dst.)
  python tools/chat_cli.py --demo     # jalankan skrip percakapan dan tulis docs/contoh_percakapan.md
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from chatbot.dialog_manager import DialogManager

DEMO = [
    ("Tanya jawab, konteks, dan slot filling",
     ["halo", "skill buat backend apa", "kalau frontend?", "roadmap belajar", "bedanya frontend sama backend", "resep nasi goreng enak"]),
    ("Konsultasi lengkap (persona: suka desain dan berdiskusi)",
     ["aku bingung mau ambil karier IT apa", "ya", "2", "1", "5", "3", "4", "1", "1", "2", "aku suka bikin desain di figma", "Roadmap belajar UI/UX Designer"]),
    ("Konsultasi dengan pertanyaan pembeda",
     ["mulai konsultasi", "4", "1", "3", "3", "2", "1", "1", "2", "lewati", "2"]),
    ("Validasi input dan reset",
     ["mulai konsultasi", "tujuh", "7", "4", "ulang"]),
]


def tampil(r, explain):
    print("BOT : " + r["jawaban"].replace("\n", "\n      "))
    if r["opsi"]:
        print("      [opsi: " + " | ".join(r["opsi"]) + "]")
    if explain:
        print("      [penjelasan: " + json.dumps(r["penjelasan"], ensure_ascii=False)[:600] + "]")


def main():
    dm = DialogManager()
    if "--demo" in sys.argv:
        out = ["# Contoh percakapan (dihasilkan otomatis oleh tools/chat_cli.py --demo)\n"]
        for judul, pesan in DEMO:
            s = dm.new_session()
            out.append("## %s\n" % judul)
            for m in pesan:
                r = dm.handle(m, s)
                out.append("**Pengguna:** %s\n" % m)
                out.append("**Bot** (mode: %s):\n\n%s\n" % (r["mode"], "\n".join("> " + l for l in r["jawaban"].split("\n"))))
        text = "\n".join(out)
        (ROOT / "docs" / "contoh_percakapan.md").write_text(text, encoding="utf-8")
        print(text)
        return
    explain = "--explain" in sys.argv
    s = dm.new_session()
    print("Ketik pesan (Ctrl+C untuk keluar). Coba: halo, mulai konsultasi, skill backend")
    while True:
        try:
            m = input("\nKAMU: ")
        except (KeyboardInterrupt, EOFError):
            print()
            break
        tampil(dm.handle(m, s), explain)


if __name__ == "__main__":
    main()
