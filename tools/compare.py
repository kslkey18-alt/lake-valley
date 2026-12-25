"""Before and after, one above the other. python tools/compare.py before.jpg after.png title out.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
b,a,t,o=sys.argv[1:]; W=1640; F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',40,index=2) if __import__('os').path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') else ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',40,index=2)
B=Image.open(b).convert('RGB'); s=B.width/2576; B=B.crop((int(116*s),int(292*s),B.width,int(1160*s))); A=Image.open(a).convert('RGB'); H=round(W*A.height/A.width); B=B.resize((W,round(W*B.height/B.width)),3); A=A.resize((W,H),3)
C=Image.new('RGB',(W,B.height+H+2*76),(17,24,21)); d=ImageDraw.Draw(C); d.text((28,12),'之前，你的截图：'+t,font=F,fill=(170,180,174)); C.paste(B,(0,76)); d.text((28,76+B.height+12),'现在',font=F,fill=(255,232,190)); C.paste(A,(0,152+B.height)); C.save(o,quality=92)
