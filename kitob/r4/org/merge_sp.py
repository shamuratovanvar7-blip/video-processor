# shrift.py bo'laklarini (sp0..sp3, sahifalar k, k+4, ...) tartib bilan birlashtirish
import sys, fitz
S = sys.argv[1]; out = fitz.open()
parts = [fitz.open(f'{S}/sp{k}.pdf') for k in range(4)]
for i in range(int(sys.argv[3])):
    out.insert_pdf(parts[i % 4], from_page=i // 4, to_page=i // 4)
out.save(sys.argv[2], garbage=4, deflate=True)
print(len(out))
