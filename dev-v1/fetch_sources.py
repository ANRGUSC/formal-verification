#!/usr/bin/env python3
"""Fetch the pinned project sources of dev.json into src/ (or the folder given). Existing folders are left alone."""
import json,pathlib,subprocess as sp,sys
K=pathlib.Path(__file__).resolve().parent;S=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else K/'src')
for n,p in json.loads((K/'dev.json').read_text())['projects'].items():
    d=S/n
    if d.exists(): continue
    d.mkdir(parents=True);g=lambda *a:sp.run(['git','-C',str(d),*a],check=True)
    g('init','-q');g('remote','add','origin',p['url']);g('fetch','-q','--depth','1','origin',p['commit']);g('checkout','-q','FETCH_HEAD');print(n,p['commit'])
