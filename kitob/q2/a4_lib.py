import sys
sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import pymupdf
from remove_black import redact, snapshot, strip_source, compact, R, G_COV, G_TCH, G_NONE, IMG, IMG_NONE, TXT, TXT_NONE, words_in
BASE='/home/user/video-processor/kitob/q2/s3.pdf'
def load():
    d=pymupdf.open(BASE)
    d.select(list(range(84,112)))
    return d
def pg(d,n): return d[n-85]
def render(d,n,path,dpi=110,clip=None):
    pg(d,n).get_pixmap(dpi=dpi,clip=clip).save(path)
def objs(page,rect):
    r=R(rect)
    out=[]
    for dr in page.get_drawings():
        if dr['rect'].intersects(r):
            cov = r.contains(dr['rect'])
            out.append(('D',[round(x,1) for x in dr['rect']],dr.get('fill'),dr.get('color'),len(dr['items']),'COV' if cov else 'part'))
    for im in page.get_image_info(xrefs=True):
        if R(im['bbox']).intersects(r):
            out.append(('I',[round(x,1) for x in im['bbox']],im['xref'],'COV' if r.contains(R(im['bbox'])) else 'part'))
    return out
