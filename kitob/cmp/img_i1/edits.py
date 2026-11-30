import json
def E(file,pages,xref,items): return dict(file=file,pages=pages,xref=xref,items=items)
def it(box,text,bold=False,**k): return dict(box=list(box),text=text,bold=bold,**k)
carbon=lambda: [it((27,41,55,79),"6",True),it((64,88,141,175),"C"),it((37,193,170,224),"Carbon")]
mg=lambda: [it((289,85,322,115),"12",True),it((288,125,395,186),"Mg"),it((279,190,405,215),"Magnesium"),it((131,145,172,176),"Mg",True)]
edits=[
 E(1,[7],1129,[it((74,134,132,161),"HCl",True)]),
 E(1,[7],1130,[it((86,164,168,185),"NaOH")]),
 E(1,[13],1278,[it((99,73,153,118),"O2",True)]),
 E(1,[13],1279,[it((100,105,211,138),"KMnO4"),it((445,38,503,80),"O2",True)]),
 E(1,[13],1282,[it((100,105,211,138),"KMnO4"),it((445,38,503,80),"O2",True)]),
 E(1,[13],2868,[it((30,30,64,76),"5",True),it((62,88,134,167),"B"),it((36,185,163,224),"Boron"),it((197,98,265,151),"+5",True)]),
 E(1,[13],2862,carbon()),
 E(1,[13],2866,carbon()),
 E(1,[13],2863,[it((34,36,63,74),"8",True),it((61,86,134,161),"O"),it((35,181,156,210),"Oxygen")]),
 E(1,[13],2864,mg()),
 E(1,[13],2867,mg()),
 E(1,[13],2865,[it((26,32,74,71),"20",True),it((34,86,152,147),"Ca"),it((28,163,152,192),"Calcium"),it((320,37,347,70),"6",True),it((344,80,407,147),"C"),it((317,160,431,190),"Carbon")]),
 E(1,[18],1322,[it((176,518,294,597),"H2O",True)]),
]
json.dump(edits,open('cmp/img_i1/edits_draft.json','w'),indent=1,ensure_ascii=False)
