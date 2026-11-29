"""Ambil tangkapan layar UI untuk laporan (Bab IV) memakai Playwright + Chromium headless.

Prasyarat:  pip install playwright && python -m playwright install chromium
Jalankan server dulu (python app.py), lalu:
    python tools/screenshots.py [http://127.0.0.1:5000]
Hasil: docs/screenshots/*.png. Catatan: font Google dimuat dari internet; tanpa internet
tampilan memakai font sistem sebagai cadangan.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
errors = []


def tunggu(page, ms=900):
    page.wait_for_function("document.querySelectorAll('.typing').length === 0")
    page.wait_for_timeout(ms)


def kirim(page, teks):
    page.fill("#composer-input", teks)
    page.keyboard.press("Enter")
    page.wait_for_timeout(150)
    tunggu(page)


def klik(page, kirim_val):
    page.click('[data-kirim="%s"]' % kirim_val)
    page.wait_for_timeout(150)
    tunggu(page)


def buka(browser, w, h):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, bypass_csp=True)
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append("pageerror: %s" % e))
    page.on("console", lambda m: errors.append("console.%s: %s" % (m.type, m.text)) if m.type in ("error",) else None)
    page.goto(BASE)
    page.wait_for_selector("#radar polygon", state="attached")
    page.wait_for_timeout(500)
    return page


with sync_playwright() as p:
    b = p.chromium.launch()

    # --- Desktop
    page = buka(b, 1440, 900)
    page.screenshot(path=str(OUT / "01-beranda-desktop.png"))
    page.click("#btn-mulai"); tunggu(page)
    for v in ["2", "1", "5", "3"]:
        klik(page, v)
    page.screenshot(path=str(OUT / "02-konsultasi-desktop.png"))
    for v in ["4", "1", "1", "2"]:
        klik(page, v)
    kirim(page, "aku suka bikin desain di figma")
    page.screenshot(path=str(OUT / "03-rekomendasi-desktop.png"))
    page.click("#btn-reset"); page.wait_for_timeout(500)
    kirim(page, "skill buat backend apa")
    kirim(page, "kalau frontend?")
    page.screenshot(path=str(OUT / "04-tanya-jawab-desktop.png"))
    kirim(page, "bedanya frontend sama backend")
    page.screenshot(path=str(OUT / "05-perbandingan-desktop.png"))
    page.close()

    # --- Mobile
    page = buka(b, 390, 844)
    page.screenshot(path=str(OUT / "06-beranda-mobile.png"))
    page.click("#btn-mulai"); tunggu(page)
    for v in ["2", "1", "5"]:
        klik(page, v)
    page.screenshot(path=str(OUT / "07-konsultasi-mobile.png"))
    page.click("#btn-panel"); page.wait_for_timeout(500)
    page.screenshot(path=str(OUT / "08-panel-mobile.png"))
    page.close()
    b.close()

print("Tangkapan layar tersimpan di", OUT)
print("Galat konsol/halaman:", errors if errors else "tidak ada")
