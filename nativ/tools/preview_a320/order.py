#!/usr/bin/env python3
# Writes a copy of a plane file with its click zones in the order of an older file, so that functest.sh compares like with like: order.py OLD NEW OUT
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(HERE)); S=os.environ.get('WORK','/tmp/preview_a320'); os.makedirs(S,exist_ok=True)
import sys
o=[l.split()[1] for l in open(sys.argv[1],encoding='utf8') if l.startswith('hot ')]; L=open(sys.argv[2],encoding='utf8').read().split('\n'); ix=[i for i,l in enumerate(L) if l.startswith('hot ')]; H=[L[i] for i in ix]; r=[]
for n in o:
    k=next((j for j,h in enumerate(H) if h.split()[1]==n),None)
    if k is not None: r.append(H.pop(k))
r+=H
for i,h in zip(ix,r): L[i]=h
open(sys.argv[3],'w',encoding='utf8').write('\n'.join(L))
