from mk2 import *
TEAL=[0.18,0.55,0.55]
it=[]
def L(parts): it.extend(I(b,t) for b,t in parts)
def plus(b): it.append(I(b,"+",size=11.5,thr=30,baseline_pad=0.3))
def minus(b): it.append(I(b,"−",size=11.5,thr=30,baseline_pad=2.9))
L([((139,168,271,248),"Na"),((591,165,748,248),"OH"),((1266,168,1422,248),"NH"),((1428,239,1458,287),"4"),
   ((1777,165,1878,248),"Cl"),((2365,165,2496,248),"Cu"),((2503,157,2529,204),"2"),
   ((2896,168,3053,248),"NO"),((3062,240,3090,288),"3"),((3140,240,3166,287),"2")])
plus((276,163,320,209)); minus((756,181,800,193)); plus((1464,163,1508,209)); minus((1885,181,1929,193)); plus((2536,163,2580,209))
it.append(I((2861,160,2886,274),"(",size=16.4,baseline_pad=-3.8)); it.append(I((3100,160,3124,274),")",size=16.4,baseline_pad=-3.8))
for x in (412,1597,2672): it.append(I((x,198,x+71,242),"IB",TEAL,bold=True))
for x0,x1 in ((619,770),(1776,1929),(2934,3086)): it.append(I((x0,362,x1,407),"QKB",BLUE,bold=True))
dump(1373,it)
