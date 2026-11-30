from mk import build
B={"bold":True,"exp":9,"thr":25,"eyb":8}; T={"bold":True,"size":10.6,"exp":9,"thr":25,"eyb":8}; L={"bold":True,"size":14.4}; M={"bold":True,"size":8.8,"baseline_pad":1.4}
build(1360,[
[75,40,980,108,"Na2O2 — natriy peroksid",T],
[315,185,555,235,"ion bog‘",B],[1165,185,1405,235,"ion bog‘",B],
[358,395,482,450,"Na^{+}",{"bold":True,"size":10}],[1238,395,1362,450,"Na^{+}",{"bold":True,"size":10}],
[675,390,755,455,"O",L],[967,390,1048,455,"O",L],
[768,338,805,358,"−",M],[1060,338,1097,358,"−",M],
[676,585,1048,635,"O–O qutbsiz",B],
[78,728,280,780,"ion: 2",B],[385,728,732,780,"qutbsiz: 1",B],[840,728,1048,780,"σ = 1",B],
])
