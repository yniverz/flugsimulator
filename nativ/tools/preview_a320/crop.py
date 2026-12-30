#!/usr/bin/env python3
import os
# crop.py photo x0 y0 x1 y1 k out : enlarged crop with ruler in photo pixels
import sys
from PIL import Image,ImageDraw
P=os.environ.get('PHOTOS','.')+'/a320_'
n,x0,y0,x1,y1,k,o=sys.argv[1:8]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); k=float(k)
i=Image.open((P+n+'.jpg') if '/' not in n else n).convert('RGB').crop((x0,y0,x1,y1)); i=i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS); d=ImageDraw.Draw(i)
st=next(s for s in (5,10,20,50,100,200) if s*k>=55)
for x in range(-(-x0//st)*st,x1,st): d.line(((x-x0)*k,0,(x-x0)*k,i.height),fill=(255,0,255) if x%(st*5)==0 else (120,120,120)); d.text(((x-x0)*k+2,1),str(x),fill=(255,255,0))
for y in range(-(-y0//st)*st,y1,st): d.line((0,(y-y0)*k,i.width,(y-y0)*k),fill=(255,0,255) if y%(st*5)==0 else (120,120,120)); d.text((1,(y-y0)*k+1),str(y),fill=(255,255,0))
i.save(o)
