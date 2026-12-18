# -*- coding: utf-8 -*-
# Inlines the fonts (Schibsted Grotesk, JetBrains Mono — both SIL OFL) into every SVG,
# so GitHub shows the real type. Reads src/*.svg, writes img/*.svg.
# Run: python build.py   (uses fonttools + brotli when installed to subset the fonts;
# without them it embeds the full woff2 files, which renders the same and is just bigger)
import base64
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
MEDIA = 'fonts'
FONTS = {'SG': 'SchibstedGrotesk.woff2', 'JB': 'JetBrainsMono.woff2'}
os.makedirs('img', exist_ok=True)

try:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    HAVE_FONTTOOLS = True
except Exception:
    HAVE_FONTTOOLS = False


def face(name, text):
    path = os.path.join(MEDIA, FONTS[name])
    if HAVE_FONTTOOLS:
        f = TTFont(path)
        s = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
        s.populate(text=text)
        s.subset(f)
        b = io.BytesIO()
        f.flavor = 'woff2'
        f.save(b)
        data = b.getvalue()
    else:
        with open(path, 'rb') as fh:
            data = fh.read()
    return ("@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}"
            % (name, base64.b64encode(data).decode()))


mode = 'subset' if HAVE_FONTTOOLS else 'full'
for src in sorted(glob.glob('src/*.svg')):
    svg = open(src, encoding='utf-8').read()
    text = ''.join(re.findall(r'>([^<>]+)<', re.sub(r'<style>.*?</style>', '', svg, flags=re.S))) + ' '
    used = []
    if re.search(r'class="s[ "]', svg):
        used.append('SG')
    if re.search(r'class="m[ "]', svg):
        used.append('JB')
    svg = svg.replace('/*FONTS*/', ''.join(face(n, text) for n in used))
    out = 'img/' + os.path.basename(src)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(svg)
    print(out, round(len(svg) / 1024), 'KB')
print('fonts:', mode)
