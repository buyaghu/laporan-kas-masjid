#!/usr/bin/env python3
"""Tutup buku akhir tahun: simpan laporan tahun berjalan sebagai arsip statis.

Usage: tutup_tahun.py [index.html]

1. Baca tahun buku dari DATA (mis. "Januari 2026" -> 2026) dan pastikan data
   sudah lengkap 12 bulan.
2. Salin index.html ke arsip/<tahun>.html dengan TAHUN_TUTUP = true, menu
   Maklumat dan Hadits disembunyikan, dan diberi banner "Arsip".
3. Tambahkan <tahun> ke daftar ARSIP di index.html (tombol di menu Unduh Laporan)
   dan set TAHUN_TUTUP = true di index.html (judul: Laporan Akhir Tahun).

Setelah itu index.html siap diisi data tahun baru (update_data.py) seperti biasa.
"""
import json, os, re, sys

HTML = sys.argv[1] if len(sys.argv) > 1 else "index.html"

def fail(msg):
    print("GAGAL: " + msg); sys.exit(1)

html = open(HTML, encoding="utf-8").read()
m = re.search(r"const DATA = (\{.*?\});\n", html, re.S)
if not m:
    fail("const DATA tidak ditemukan")
data = json.loads(m.group(1))
bulan = data["bulan"]
tahun = {b["m"].split(" ")[1] for b in bulan}
if len(tahun) != 1:
    fail(f"data berisi lebih dari satu tahun: {sorted(tahun)}")
tahun = tahun.pop()
if len(bulan) != 12 or not bulan[-1]["m"].startswith("Desember"):
    fail(f"data {tahun} belum lengkap 12 bulan (bulan terakhir: {bulan[-1]['m']})")

dest_dir = os.path.join(os.path.dirname(os.path.abspath(HTML)), "arsip")
dest = os.path.join(dest_dir, f"{tahun}.html")
if os.path.exists(dest):
    print(f"Catatan: {dest} sudah ada dan akan ditimpa.")

a = html
a, n = re.subn(r"const TAHUN_TUTUP = (?:true|false);", "const TAHUN_TUTUP = true;", a, count=1)
if not n: fail("baris TAHUN_TUTUP tidak ditemukan")
a = re.sub(r"const ARSIP = \[[^\]]*\];", "const ARSIP = [];", a, count=1)
a = re.sub(r"<title>(.*?)</title>", rf"<title>\1 - Arsip {tahun}</title>", a, count=1)
a = a.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
# sembunyikan Maklumat & Hadits (isinya pekanan, tidak relevan untuk arsip)
a = a.replace('  <a href="#maklumat">', '  <a href="#maklumat" hidden>', 1)
a = a.replace('  <a href="#hadits">', '  <a href="#hadits" hidden>', 1)
a = a.replace('</style>', '  #maklumat,#hadits{display:none!important}\n'
              '  .arsipBar{background:var(--gold);color:var(--ink);text-align:center;padding:8px 12px;font-weight:600;font-size:14px}\n'
              '  .arsipBar a{color:var(--teal);margin-left:8px}\n</style>', 1)
a, n = re.subn(r"(<body[^>]*>)", rf'\1\n<div class="arsipBar">Arsip laporan tahun {tahun} (sudah tutup buku). '
               r'<a href="../">Lihat laporan tahun berjalan →</a></div>', a, count=1)
if not n: fail("tag <body> tidak ditemukan")
os.makedirs(dest_dir, exist_ok=True)
open(dest, "w", encoding="utf-8").write(a)

m2 = re.search(r"const ARSIP = \[([^\]]*)\];", html)
if not m2: fail("baris const ARSIP tidak ditemukan di index.html")
daftar = sorted(set(json.loads("[" + m2.group(1) + "]")) | {tahun})
html = html.replace(m2.group(0), "const ARSIP = " + json.dumps(daftar) + ";", 1)
# halaman utama tetap menampilkan tahun ini (sudah final) sampai data tahun baru masuk;
# update_data.py mengembalikan TAHUN_TUTUP ke false saat data tahun baru dipasang.
html = re.sub(r"const TAHUN_TUTUP = (?:true|false);", "const TAHUN_TUTUP = true;", html, count=1)
open(HTML, "w", encoding="utf-8").write(html)
print(f"OK: arsip/{tahun}.html dibuat; ARSIP = {daftar}")
