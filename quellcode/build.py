#!/usr/bin/env python3
"""Fasst index.html und js/*.js zu einer einzigen Datei ../Flugsimulator.html zusammen."""
import re, pathlib
d = pathlib.Path(__file__).resolve().parent
html = (d / 'index.html').read_text('utf8')
html = re.sub(r'<script src="([^"]+)"></script>', lambda m: '<script>\n' + (d / m[1]).read_text('utf8') + '</script>\n', html)
(d.parent / 'Flugsimulator.html').write_text(html, 'utf8')
print('Flugsimulator.html', len(html) // 1024, 'KB')
