import sys,json,subprocess
# usage: mk_auto.py xref x0 y0 x1 y1 gap thr "t1|t2|..." bold(0/1) [extra json]
xref=sys.argv[1]
out=subprocess.run(["python3","-I","auto.py",xref]+sys.argv[2:8],capture_output=True,text=True).stdout.split("\n")
boxes=[list(map(int,l.split()[:4])) for l in out if l.strip()]
texts=sys.argv[8].split("|")
assert len(boxes)==len(texts),(len(boxes),len(texts))
extra=json.loads(sys.argv[10]) if len(sys.argv)>10 else {}
it=[dict(box=b,text=t,bold=bool(int(sys.argv[9])),**extra) for b,t in zip(boxes,texts)]
json.dump(it,open(f"items_{xref}.json","w"),ensure_ascii=False)
print(len(it))
