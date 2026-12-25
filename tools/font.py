"""Cuts the title face (Noto Serif CJK SC Bold, SIL OFL 1.1) down to the characters the page shows in it."""
from fontTools import subset; from fontTools.ttLib import TTCollection
T=''.join(sorted(set('湖边山谷湖边小屋码头花田大橡树篝火营地湖西柳岸凉亭松林小路瀑布木桥白桦林')))
c=TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'); f=next(x for x in c.fonts if x['name'].getDebugName(1)=='Noto Serif CJK SC' or 'CJK SC' in (x['name'].getDebugName(4) or ''))
o=subset.Options(); o.flavor='woff2'; o.layout_features=[]; o.name_IDs=[0,1,2,13,14]; s=subset.Subsetter(o); s.populate(text=T); s.subset(f); f.flavor='woff2'; f.save('title.woff2'); import os; print(len(T),'characters',os.path.getsize('title.woff2'),'bytes')
