#!/usr/bin/env python3
# sheet.py <out.png> <columns> <in.png> ... : pictures side by side with their names
import sys
from PIL import Image, ImageDraw
o, c, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; im = [Image.open(p).convert('RGB') for p in f]; w, h = im[0].size; k = min(1, 1920 / (w * c)); w, h = int(w * k), int(h * k); s = Image.new('RGB', (w * c, h * -(-len(f) // c)))
for i, (p, q) in enumerate(zip(f, im)): x, y = i % c * w, i // c * h; s.paste(q.resize((w, h), Image.LANCZOS), (x, y)); d = ImageDraw.Draw(s); n = p.split('/')[-1][:-4]; d.rectangle((x, y, x + 7 * len(n) + 8, y + 14), fill=0); d.text((x + 4, y + 2), n, fill='yellow')
s.save(o)
