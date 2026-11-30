import sys
sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import pymupdf, numpy as np, cv2, vectorize as vz
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/'
names={887:'H2',889:'O2',891:'N2',893:'Cl2',895:'F2',897:'O3',899:'CO2',901:'CO',903:'NH3',905:'CH4',907:'SO2',909:'H2S',911:'NO2'}
def fit(ref, nmax=4, frac=0.3):
    g=ref.min(2)
    m=g<232
    m=ndi.binary_opening(ndi.binary_closing(m,iterations=2),iterations=2)
    m=ndi.binary_fill_holes(m)
    dt=ndi.distance_transform_edt(m)
    out=[]; d=dt.copy()
    r0=dt.max()
    yy0,xx0=np.ogrid[:d.shape[0],:d.shape[1]]
    for _ in range(nmax*3):
        if len(out)>=nmax: break
        y,x=np.unravel_index(d.argmax(),d.shape); r=d[y,x]
        if r<frac*r0: break
        if any((x-a)**2+(y-b)**2<(0.85*c)**2 for a,b,c in out):
            d[(xx0-x)**2+(yy0-y)**2<(0.75*r)**2]=0; continue
        out.append((float(x),float(y),float(r)))
        yy,xx=np.ogrid[:d.shape[0],:d.shape[1]]
        d[(xx-x)**2+(yy-y)**2<(0.75*r)**2]=0
    return out,m
if __name__=='__main__':
    doc=pymupdf.open('/home/user/video-processor/kitob/q2/a3_B2.pdf'); pg=doc[81]
    info={i['xref']:i['bbox'] for i in pg.get_image_info(xrefs=True)}
    tiles=[]
    for x,n in names.items():
        ref,dpi=vz.render_ref(doc,82,info[x])
        cs,m=fit(ref)
        vis=ref.copy()
        for i,(a,b,c) in enumerate(cs): cv2.circle(vis,(int(a),int(b)),int(c),(0,200,0),3); cv2.putText(vis,str(i),(int(a)-8,int(b)+8),cv2.FONT_HERSHEY_SIMPLEX,1.5,(0,0,255),3)
        print(x,n,ref.shape[:2],[(round(a),round(b),round(c)) for a,b,c in cs])
        s=300/vis.shape[0]; tiles.append(cv2.resize(vis,(int(vis.shape[1]*s),300)))
    for k,(a,b) in enumerate([(0,5),(5,9),(9,13)]):
        row=tiles[a:b]; W=sum(t.shape[1]+6 for t in row); out=np.full((300,W,3),128,np.uint8); xx=0
        for t in row: out[:,xx:xx+t.shape[1]]=t; xx+=t.shape[1]+6
        cv2.imwrite(S+f'fit{k}.png',cv2.cvtColor(out,cv2.COLOR_RGB2BGR))
