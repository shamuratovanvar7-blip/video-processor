import sys
sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import pymupdf, numpy as np, cv2, vectorize as vz
S='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/'
doc=pymupdf.open('/home/user/video-processor/kitob/q2/a3_B2.pdf')
pg=doc[81]
names={887:'H2',889:'O2',891:'N2',893:'Cl2',895:'F2',897:'O3',899:'CO2',901:'CO',903:'NH3',905:'CH4',907:'SO2',909:'H2S',911:'NO2'}
info={i['xref']:i['bbox'] for i in pg.get_image_info(xrefs=True)}
tiles=[]
for x,n in names.items():
    ref,cs=vz.propose(doc,82,info[x],png=S+f'pr_{x}.png')
    print(x,n,[ (round(a),round(b),round(c)) for a,b,c in cs], ref.shape)
    im=cv2.imread(S+f'pr_{x}.png'); s=300/im.shape[0]; tiles.append(cv2.resize(im,(int(im.shape[1]*s),300)))
for k,(a,b) in enumerate([(0,5),(5,9),(9,13)]):
    row=tiles[a:b]; W=sum(t.shape[1]+6 for t in row)
    out=np.full((300,W,3),128,np.uint8); xx=0
    for t in row: out[:,xx:xx+t.shape[1]]=t; xx+=t.shape[1]+6
    cv2.imwrite(S+f'prm{k}.png',out)
