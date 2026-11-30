import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2')
import b2_lib, vectorize as vz, pymupdf, json
d=pymupdf.open('/home/user/video-processor/kitob/q2/b2_work.pdf')
def bb(p,x): return {i['xref']:i['bbox'] for i in d[p-1].get_image_info(xrefs=True)}[x]
J=[ (49,792,[(256,269,116),(391,269,115),(257,410,119),(391,410,125)]),
 (49,794,[(337.4,339.5,205.7)]),
 (56,893,[(235.3,208.0,176.1)]),
 (56,895,[(227.0,207.8,172.2)]),
 (56,897,[(179,178,95),(280,176,82),(181,277,84),(280,278,95)]),
 (50,818,[(143,154,95),(242,154,85),(143,254,86),(242,256,95)]),
 (50,815,[(213.7,212.1,171.9)]),
]
for p,x,c in J:
    r=vz.replace(d,p,bb(p,x),c,hide_xrefs=[x],check_png=f'/tmp/claude-0/s/c_{x}.png',apply=False)
    print(p,x,r)
