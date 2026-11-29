import sys; sys.path.insert(0,'.')
import pymupdf, numpy as np, vectorize as vz
V5=pymupdf.open("../../Kimyo_1-qism_yakuniy_v5.pdf"); doc=None
rect=(411,450,483,498)
na=(252,282,189); cl=(709,281,216)
def go(check="nacl_chk.png",apply=True):
    ig=[(na[0]-0.55*na[2],na[1]-0.5*na[2],na[0]+0.62*na[2],na[1]+0.55*na[2]),]
    ig2=[(cl[0]-0.5*cl[2],cl[1]-0.5*cl[2],cl[0]+0.55*cl[2],cl[1]+0.55*cl[2])]
    ex=[dict(ignore=ig,spec_manual=dict(c=(190,205),rx=38,ry=22,angle=-12),rim_w=0.012),
        dict(ignore=ig2,spec_manual=dict(c=(634,192),rx=42,ry=24,angle=-8),rim_w=0.012)]
    rod=dict(rect=(430,257,520,303),colors=[(88,90,96),(150,152,158),(215,217,225),(213,215,223),(145,147,155),(170,172,180),(68,70,69)])
    s=13.9
    lab=[dict(text="Na",c=(na[0],na[1]),size_px=10.99*s,color=(255,255,255)),dict(text="Cl",c=(cl[0],cl[1]),size_px=10.99*s,color=(255,255,255))]
    return vz.replace(doc,8,rect,[na,cl],ref_doc=V5,cover=(255,255,255),shadow=(470,558,440,58,(211,211,213)),labels=lab,check_png=check,refine_span=8,extra=ex,rods=[rod],apply=apply)
if __name__=="__main__":
    print(go(apply=False))
