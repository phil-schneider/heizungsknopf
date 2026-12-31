"""Macht aus anleitung/kurzanleitung.md das PDF zum Ausdrucken (eine Seite A4).

Aufruf:  python3 kurzanleitung_pdf.py      (nach jeder Änderung an kurzanleitung.md)
Braucht Python mit markdown, Playwright und Chromium; optional CHROME=/pfad/zu/chrome.
"""
import os
import markdown
from playwright.sync_api import sync_playwright

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../anleitung')
CSS = '''@page{size:A4;margin:14mm 15mm}body{font:11pt/1.38 Roboto,"DejaVu Sans",sans-serif;color:#111;margin:0}
h1{font-size:20pt;margin:0 0 8pt}h2{font-size:13.5pt;margin:13pt 0 5pt}p,ul{margin:6pt 0}li{margin:3pt 0}ul{padding-left:16pt}
table{border-collapse:collapse;width:100%}th,td{border:1px solid #999;padding:4pt 7pt;text-align:left;vertical-align:top}th{background:#eee}
code{font:10pt "DejaVu Sans Mono",monospace;background:#f1f1f1;padding:1pt 3pt;border-radius:2pt;white-space:nowrap}'''

with open(os.path.join(DIR, 'kurzanleitung.md'), encoding='utf-8') as f:
    html = markdown.markdown(f.read(), extensions=['tables', 'sane_lists'])
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME'))
    page = br.new_page()
    page.set_content('<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Kurzanleitung Heizungsknopf</title><style>%s</style></head><body>%s</body></html>' % (CSS, html))
    page.pdf(path=os.path.join(DIR, 'kurzanleitung.pdf'), prefer_css_page_size=True, print_background=True)
    br.close()
