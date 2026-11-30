import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2/a1')
from flat import *
def do17(d):
    draw_discs(d,17,(93,243.8,141,273),[(218,204,146),(445,190,88)],hide=[1348],halo=False,stroke=(0.6,0.6,0.6),sw=0.05)
    draw_discs(d,17,(89.2,474.8,144,511.5),[(337,257,136),(160,188,92),(205,367,97),(527,283,98),(608,120,55)],hide=[1357],halo=False,stroke=(0.6,0.6,0.6),sw=0.05)
def do18a(d):
    draw_discs(d,18,(105,137.2,157.5,179.2),[(380,279,126),(228,178,95),(528,178,98),(230,380,95),(530,380,95),(130,88,45),(655,456,45)],hide=[1366],halo=False,stroke=(0.6,0.6,0.6),sw=0.05)
if __name__=='__main__':
    d=pymupdf.open('/home/user/video-processor/kitob/q2/s3.pdf'); d.select(list(range(28)))
    do17(d); do18a(d)
    d[16].get_pixmap(dpi=300,clip=pymupdf.Rect(85,235,150,515)).save('p17a.png')
    d[17].get_pixmap(dpi=300,clip=pymupdf.Rect(100,130,165,185)).save('p18a.png')
