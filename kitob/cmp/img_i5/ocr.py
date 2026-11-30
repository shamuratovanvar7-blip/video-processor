import json,sys
inp={e["xref"]:e for e in json.load(open("../imgedits/i5_input.json"))}
for i,t in enumerate(inp[int(sys.argv[1])]["texts"]):
    xs=[p[0] for p in t["box"]];ys=[p[1] for p in t["box"]]
    print(i,repr(t["text"]),min(xs),min(ys),max(xs),max(ys))
