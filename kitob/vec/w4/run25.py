from mk25 import *
import pymupdf
SRC="/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf"
doc=pymupdf.open(SRC); pg=doc[24]
for x,ROWS,SC in ((1208,230,4),(1209,230,4),(1210,230,4),(1211,68,8),(1212,80,8)):
    rects=pg.get_image_rects(x); print(x,rects)
    for p in range(len(doc)):
        if p!=24 and any(i[0]==x for i in doc[p].get_images(full=True)): print("also on page",p+1)
    raw=cv2.cvtColor(cv2.imread(f"x{x}.png"),cv2.COLOR_BGR2RGB)
    ref=cv2.resize(raw[:ROWS],None,fx=SC,fy=SC,interpolation=cv2.INTER_CUBIC)
    import mk25; mk25.RS['black']=1.3 if x==1212 else 1.06
    bs,M=balls(ref,minr=(70 if SC==8 else 30)); od=order_of(bs,M,ref.shape); an=analyse(ref,bs,M)
    pdf=vs.build_pdf(ref,od,an,stroke_frac=0.012)
    # inpaint under balls
    mask=np.zeros(raw.shape[:2],np.uint8)
    for b in bs:
        cv2.circle(mask,(int(round(b['c'][0]/SC)),int(round(b['c'][1]/SC))),int(np.ceil(b['r']/SC))+1,255,-1)
    inp=cv2.inpaint(raw,mask,3,cv2.INPAINT_TELEA)
    cv2.imwrite(f"inp{x}.png",cv2.cvtColor(inp,cv2.COLOR_RGB2BGR))
    r=rects[0]; hrow=r.height*ROWS/raw.shape[0]
    reg=pymupdf.Rect(r.x0,r.y0,r.x1,r.y0+hrow)
    pg.replace_image(x,stream=cv2.imencode(".jpg",cv2.cvtColor(inp,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,93])[1].tobytes())
    pg.show_pdf_page(reg,pymupdf.open("pdf",pdf),0)
doc.select([25-1]); doc.save("p25_out.pdf",garbage=3,deflate=True)
