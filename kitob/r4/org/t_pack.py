import fitz,sys
sys.path.insert(0,'.')
from sep import clean
from pack import *
SRC='/home/user/video-processor/kitob/Organik_kimyo_Alkanlar.pdf'
orig=fitz.open(SRC)
ed=fitz.open(SRC)
for p in ed: clean(p)
ed=fitz.open('pdf',ed.tobytes())
st=build_strip([(ed,i) for i in range(len(ed))])
cuts=pack(st)
print(len(cuts),[(round(a),round(b),round(b-a)) for a,b in cuts])
hf=[(orig,min(k,len(orig)-1)) for k in range(len(cuts))]
render(st,cuts,hf,sys.argv[1])
