"""Append coded rows to pilot_references.csv. Each batch file defines DOCS and ROWS."""
import csv, sys, importlib.util
CSV='/home/claude/genre-case-studies/review-pilot/pilot_references.csv'
def load(path):
    spec=importlib.util.spec_from_file_location('b',path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
m=load(sys.argv[1])
with open(CSV,encoding='utf-8-sig') as f: rows=list(csv.reader(f)); n=len(rows)-1
done={r[1] for r in rows[1:]}
out=[]
for doc,refs in m.ROWS:
    d=m.DOCS[doc]
    if d[0] in done: sys.exit('already coded: '+d[0])
    for ref in refs:
        t,tt,on,rel,st,status,ev=ref[:7]; claim=ref[7] if len(ref)>7 else 'critic'; strength=ref[8] if len(ref)>8 else 'asserted'; note=ref[9] if len(ref)>9 else ''
        out.append(list(d)+[t,tt,on,rel,st,status,claim,strength,ev,note])
with open(CSV,'a',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    for i,r in enumerate(out): assert len(r)==16,r; w.writerow([f'R{n+1+i}']+r)
print('added',len(out),'total',n+len(out))
