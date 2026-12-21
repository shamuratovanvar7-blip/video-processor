"""p08 - sahifalar 71-80 (0-based 70..79) tuzatishlari."""
import pymupdf

W = (1, 1, 1)
CY = (0.0, 0.8, 1.0)


# ---------------------------------------------------------------- yordamchilar
def tlen(L, fontname, s, size):
    ff = L.fontfile(fontname)
    return pymupdf.Font(fontfile=ff).text_length(s, fontsize=size)


def span_of(L, page, old, occ=0):
    r, s = L.find_span(page, old, occ)
    return r, s


def rt_fit(L, page, old, new, occ=0, align='left', **kw):
    """L.rt, lekin yangi matn uzunligi farq qilsa o'ng/markazga tekislaydi."""
    r, s = L.find_span(page, old, occ)
    fn = kw.get('font') or s['font']
    sz = kw.get('size') or s['size']
    wo = tlen(L, fn, old, sz)
    wn = tlen(L, fn, new, sz)
    dx = 0
    if align == 'right':
        dx = wo - wn
    elif align == 'center':
        dx = (wo - wn) / 2
    L.rt(page, old, new, occ=occ, dx=dx, **kw)


def show(L, doc, pno, clip, x, y, srcpno=None):
    """asl sahifaning `clip` bo'lagini (x, y) chap-yuqori nuqtaga qo'yish."""
    c = pymupdf.Rect(clip)
    dst = pymupdf.Rect(x, y, x + c.width, y + c.height)
    doc[pno].show_pdf_page(dst, L.orig(doc, 0), pno if srcpno is None else srcpno,
                           clip=c, overlay=True)


def lay_line(L, doc, pno, items, x, dy=0.0):
    """items: [(clip(x0,y0,x1,y1), gap_before)] -> qatorni x dan boshlab joylash.
    Har so'zning chap chegarasi = clip.x0 deb olinadi."""
    cur = x
    for it in items:
        clip, gap = it[0], it[1]
        d = it[2] if len(it) > 2 else dy
        c = pymupdf.Rect(clip)
        cur += gap
        show(L, doc, pno, c, cur, c.y0 + d)
        cur += c.width
    return cur


def redraw_outline(page, items, width, dashes, color=CY):
    sh = page.new_shape()
    for it in items:
        if it[0] == 'l':
            sh.draw_line(it[1], it[2])
        elif it[0] == 'c':
            sh.draw_bezier(it[1], it[2], it[3], it[4])
    sh.finish(color=color, width=width, dashes=dashes, closePath=False, fill=None)
    sh.commit()


# ---------------------------------------------------------------- asosiy
def apply(doc, L):
    # ============================== 71-bet (idx 70)
    p = doc[70]
    # [0] ikkilangan punktir kontur: eski (0.6-qalinlik) soyali kontur ustini yopib,
    #     asosiy (0.75) konturni qayta chizamiz
    o = L.orig(doc, 0)[70]
    boxes = []
    for dr in o.get_drawings():
        r = dr['rect']
        if (dr['type'] == 's' and abs((dr.get('width') or 0) - 0.75) < 0.01 and
                dr.get('dashes') and 665 < r.y0 < 672 and 740 < r.y1 < 752):
            boxes.append(dr)
    assert len(boxes) == 2, len(boxes)
    for dr in boxes:
        r = dr['rect']
        x0, x1 = r.x0 - 1.6, r.x1 + 1.6
        y0, y1 = r.y0 - 1.0, 755.6
        L.cover(p, (x0, y0, x1, y0 + 3.4), W)          # tepa polosa
        L.cover(p, (x0, 743.4, x1, y1), W)               # past polosa
        L.cover(p, (x0, y0, x0 + 3.2, y1), W)            # chap
        L.cover(p, (x1 - 3.2, y0, x1, y1), W)            # o'ng
        L.cover(p, (x0, y0, x0 + 13, y0 + 13), W)        # burchaklar
        L.cover(p, (x1 - 13, y0, x1, y0 + 13), W)
        redraw_outline(p, dr['items'], 0.75, '[2.25 1.8] 0')

    # [1] "Misol 2" qutisi: so'zlarni muvozanatli qatorlarga bo'lish
    lab = (370.0, 679.3, 423.4, 696.2)          # "Misol 2" yorlig'i (qizil quti)
    brm = (430.3, 678.4, 464.4, 695.0)          # Bromli
    suv = (365.5, 696.0, 382.7, 709.2)          # suv
    rng = (385.9, 696.0, 411.4, 709.2)          # rangi
    ozg = (414.6, 696.0, 468.9, 709.2)          # o'zgarmadi
    L.cover(p, (360.0, 677.5, 475.0, 709.4), W)
    # 1-qator: [Misol 2] Bromli suv
    w1 = (lab[2] - lab[0]) + 7.6 + (brm[2] - brm[0]) + 3.8 + (suv[2] - suv[0])
    x = 417.1 - w1 / 2
    lay_line(L, doc, 70, [(lab, 0), (brm, 7.6), (suv, 3.8, -13.6)], x)
    # 2-qator: rangi o'zgarmadi
    w2 = (rng[2] - rng[0]) + 3.8 + (ozg[2] - ozg[0])
    x = 417.1 - w2 / 2
    lay_line(L, doc, 70, [(rng, 0), (ozg, 3.8)], x, dy=0.0)

    # ============================== 72-bet (idx 71)
    p = doc[71]
    # [3] ramka pastki chizig'i ustidagi 'p p p p ,' qoldiqlari
    L.cover(p, (140.0, 183.0, 440.0, 189.2), W)
    # [2] Vagner harorati: hamma joyda 20 degC
    for occ in (0, 1):
        rt_fit(L, p, '0–5 °C', '20 °C', occ=0, align='center')

    # ============================== 73-bet (idx 72)
    p = doc[72]
    # [6] "R2C= -> keton ..." izohi ramka yuqori chizig'iga yaqin: 3.2 pt pastga
    L.move(doc, 72, (64.5, 335.4, 240.0, 351.0), 0, 3.2, bg=W)

    # ============================== 76-bet (idx 75)
    p = doc[75]
    # [8] nomlash: tetraftoreten -> tetraftoretilen
    L.rt(p, 'tetraftoreten', 'tetraftoretilen')
    # [9] 'vinilxlorid' izohidagi bej fonni olib tashlash (boshqa izohlar kabi oddiy kulrang matn)
    hits = p.search_for('vinilxlorid')
    occ = [i for i, h in enumerate(hits) if abs(h.x0 - 100.3) < 3 and abs(h.y0 - 214.7) < 4]
    assert len(occ) == 1, hits
    L.rt(p, 'vinilxlorid', 'vinilxlorid', occ=occ[0], pad=3.0, bg=W)
    # [11] Misol 1 / Misol 2 qutilari: hisob ifodasi uzilmasin
    L.cover(p, (68.5, 451.5, 288.0, 499.5), W)
    L.cover(p, (307.5, 483.0, 528.0, 499.5), W)
    L.cover(p, (498.5, 466.5, 528.0, 483.3), W)      # 2-quti: "n =" 2-qatordan olinadi
    # --- 1-quti
    cur = lay_line(L, doc, 75, [((75.2, 453.0, 105.8, 469.0), 0),
                                ((113.4, 453.0, 123.2, 469.0), 5.2),
                                ((137.5, 453.0, 204.0, 469.0), 7.0),
                                ((210.3, 453.0, 224.9, 469.0), 4.4),
                                ((234.4, 453.0, 241.9, 469.0), 5.8),
                                ((250.6, 453.0, 281.6, 469.0), 4.8)], 75.2)
    show(L, doc, 75, (74.9, 469.0, 218.6, 483.3), 74.9, 469.0)         # Monomer — eten (Mr = 28):
    lay_line(L, doc, 75, [((224.0, 469.0, 230.7, 483.3), 0),
                          ((235.1, 469.0, 242.5, 483.3), 3.6),
                          ((246.7, 469.0, 274.5, 483.3), 4.0),
                          ((277.9, 469.0, 281.5, 483.3), 3.0)], 75.2, dy=13.5)
    cx = 75.2 + (230.7 - 224.0) + 3.6 + (242.5 - 235.1) + 4.0 + (274.5 - 246.7) + 3.0 + (281.5 - 277.9) + 3.5
    lay_line(L, doc, 75, [((74.9, 483.3, 86.4, 497.5), 0),
                          ((89.6, 483.3, 97.1, 497.5), 3.8),
                          ((100.5, 483.3, 129.2, 497.5), 4.0)], cx)
    # --- 2-quti
    lay_line(L, doc, 75, [((502.1, 469.0, 508.8, 483.3), 0, 13.5),
                          ((512.2, 469.0, 519.7, 483.3), 3.6, 13.5),
                          ((313.9, 483.3, 341.8, 497.5), 4.0),
                          ((344.2, 483.3, 347.8, 497.5), 3.0),
                          ((350.2, 483.3, 370.3, 497.5), 3.0),
                          ((373.5, 483.3, 381.0, 497.5), 3.2),
                          ((384.3, 483.3, 413.1, 497.5), 3.9)], 313.9, dy=0)

    # ============================== 77-bet (idx 76)
    p = doc[76]
    # [12] geksadien-1,5 formulasi jadval o'ng chizig'idan chiqib ketgan: 0.945 ga siqish
    fx = (371.2, 657.0, 537.2, 672.1)
    L.cover(p, (370.5, 655.8, 538.5, 672.2), W)
    L.line(p, (529.56, 655.8), (529.56, 672.3), color=CY, width=0.3985)   # o'ng jadval chizig'i (qayta)
    tmp = pymupdf.open()
    tmp.insert_pdf(L.orig(doc, 0), from_page=76, to_page=76)
    tmp[0].draw_rect(pymupdf.Rect(529.2, 655.0, 529.9, 673.0), color=None, fill=W, width=0)   # eski chiziq bo'lagi
    nr = pymupdf.Rect(371.2, fx[1], 371.2 + (fx[2] - fx[0]) * 0.92, fx[3])
    p.show_pdf_page(nr, tmp, 0, clip=pymupdf.Rect(fx), keep_proportion=False, overlay=True)
    # [13] siklo-alkenlar -> sikloalkenlar
    r, s_ = L.find_span(p, 'siklo-alkenlar')
    hy = tlen(L, s_['font'], '-', s_['size'])
    teal = L.sample(p, (r.x0 - 30, r.y0, r.x0 - 20, r.y1))      # ko'k quti foni
    L.rt(p, 'siklo-alkenlar', 'sikloalkenlar', bg=teal)
    # keyingi so'zlarni (bilan sinflararo izomer.) defis kengligiga chapga suramiz
    r2 = p.search_for('bilan sinflararo izomer.')
    assert r2, 'tail not found'
    t = r2[0]
    L.move(doc, 76, (t.x0 - 0.6, t.y0 + 0.5, t.x1 + 1.0, t.y1 - 0.5), -hy, 0, bg=teal)

    # ============================== 78-bet (idx 77)
    p = doc[77]
    # [14] izopren IUPAC nomi katak o'ng chizig'iga yaqin: shriftni 5% kichraytirish
    L.rt(p, '2-metilbutadien-1,3', '2-metilbutadien-1,3', size=10.9)
    # [15] neytronlar soni: 'n = 6n' -> 'N(neytron) = 6n'
    lab = 'N(neytron)'
    wl = tlen(L, 'LMRoman12-Regular', lab, 11.5)
    L.move(doc, 77, (318.6, 562.2, 410.5, 575.6), wl - 6.2, 0, bg=W)
    L.cover(p, (311.8, 562.2, 318.7, 575.6), W)
    L.text(p, (312.2, 572.3), lab, font='lmroman12-regular.otf', size=11.5)

    # ============================== 79/80-bet (idx 78, 79)
    # [16] butadien-1,3 rasmi izohi (80-bet tepasidagi kulrang qator) 79-betga ko'chiriladi
    SH = -16.0
    p79 = doc[78]
    fig = (60.0, 561.5, 536.0, 768.0)
    L.move(doc, 78, fig, 0, SH, bg=W)
    cap = pymupdf.Rect(66.0, 76.5, 540.0, 91.5)       # 80-betdagi izoh (asl sahifadan)
    cap_base = 87.1                                    # asl qator asosi (y)
    bold_base = 762.9 + SH                             # butadien nomi qatori asosi (siljigandan keyin)
    ny = bold_base + 16.5 - (cap_base - cap.y0)
    p79.show_pdf_page(pymupdf.Rect(66.0, ny, 66.0 + cap.width, ny + cap.height), L.orig(doc, 0), 79,
                      clip=cap, overlay=True)
    L.cover(doc[79], cap, W)

    # ============================== 80-bet (idx 79)
    p = doc[79]
    # [17,18] butadiyen -> butadien; -diyen -> -adien
    rt_fit(L, p, 'butadiyen-1,3', 'butadien-1,3', align='right')
    rt_fit(L, p, 'butadiyen', 'butadien', align='right')
    # 'butan ->' ni 2.8 pt o'ngga surib, bo'shliqni ikki tomonga teng taqsimlaymiz
    L.move(doc, 79, (424.8, 672.8, 469.5, 685.3), 2.8, 0, bg=W)
    L.rt(p, '-diyen', '-adien')
    return
