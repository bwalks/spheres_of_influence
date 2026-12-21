"""Inject grid.json into template.html -> ../../index.html (the shareable single-file tracker)."""
import os, json
HERE=os.path.dirname(os.path.abspath(__file__))
data=json.load(open(os.path.join(HERE,'grid.json')))
tpl=open(os.path.join(HERE,'template.html')).read()
out=tpl.replace('/*MAPDATA*/null', json.dumps(data,separators=(',',':')).replace('<','\\u003c'))
open(os.path.join(HERE,'..','..','index.html'),'w').write(out)
print('wrote', len(out), 'bytes')
