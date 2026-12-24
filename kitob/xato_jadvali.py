"""Xatolar ro'yxati PDF: JSON topilmalar -> jadval (1-qism ro'yxati ko'rinishida).
usage: python3 xato_jadvali.py OUT.pdf "Sarlavha" FILE1.json [FILE2.json ...]
JSON element: {"bet", "tur": Kimyo|Imlo|Dizayn|Raqamlash, "joyi", "matn", "muammo", "tuzatish", "ehtimol"}
"""
import sys, json, html, collections
import pymupdf

out, title, files = sys.argv[1], sys.argv[2], sys.argv[3:]
items = []
for f in files:
    items += json.load(open(f, encoding='utf-8'))
items.sort(key=lambda x: (int(str(x['bet']).split(',')[0].split('–')[0]), x['tur']))
cnt = collections.Counter(x['tur'] for x in items)
BG = {'Kimyo': '#fde0e0', 'Raqamlash': '#fff6c2'}
E = lambda s: html.escape(str(s))
MATN = any(x.get('matn') for x in items)
rows = []
for n, x in enumerate(items, 1):
    m = E(x['muammo']) + (' <i>(ehtimol)</i>' if x.get('ehtimol') else '')
    st = ' style="background-color:%s"' % BG[x['tur']] if x['tur'] in BG else ''
    rows.append(f'<tr{st}><td>{n}</td><td>{E(x["bet"])}</td><td>{E(x["tur"])}</td><td>{E(x["joyi"])}</td>'
                + (f'<td>{E(x["matn"])}</td>' if MATN else '') + f'<td>{m}</td><td>{E(x["tuzatish"])}</td></tr>')
head = ''.join(f'<th>{c}</th>' for c in ('№', 'Bet', 'Tur', 'Joyi', *(['Matn'] if MATN else []), 'Muammo', 'Tuzatish'))
summary = ', '.join(f'{k} — {v}' for k, v in sorted(cnt.items()))
doc = (f'<h2>{E(title)}</h2><p>Bet: kitobdagi bet raqami. Qizil qatorlar — kimyoviy xatolar. '
       f'“ehtimol” — tekshirib ko‘rish kerak.</p><p><b>Jami: {len(items)} ta</b> ({summary})</p>'
       f'<table><tr style="background-color:#dddddd">{head}</tr>{"".join(rows)}</table>')
CSS = ('body{font-family:sans-serif;font-size:8px} h2{font-size:13px} table{width:100%;border-collapse:collapse}'
       'td,th{border:0.5px solid #888;padding:2px 3px;vertical-align:top;text-align:left}')
W, H = 842, 595          # albom A4
M = 28
story = pymupdf.Story(html=doc, user_css=CSS)
writer = pymupdf.DocumentWriter(out)
more = True
while more:
    dev = writer.begin_page(pymupdf.Rect(0, 0, W, H))
    more, _ = story.place(pymupdf.Rect(M, M, W - M, H - M))
    story.draw(dev)
    writer.end_page()
writer.close()
print(len(items), summary, 'bet', len(pymupdf.open(out)))
