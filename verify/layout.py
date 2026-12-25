"""Typesets the page's saved DOM with WeasyPrint (not a browser: layout and words only), to look at panels at phone sizes."""
import sys,re,subprocess
from weasyprint import HTML
W,H=int(sys.argv[1]),int(sys.argv[2])
def css(s):
    def med(m):
        q,b=m[1],m[2]; ok=any(all((k=='min-width' and W>=int(v)) or (k=='max-width' and W<=int(v)) or (k=='max-height' and H<=int(v)) for k,v in re.findall(r'\((min-width|max-width|max-height):(\d+)px\)',p)) and '(' in p and 'px' in p for p in q.split(',')); return b if ok else ''
    s=re.sub(r'@media\s*([^{]+)\{((?:[^{}]*\{[^{}]*\})*)\s*\}',med,s); s=re.sub(r'env\([^)]*\)','0px',s); s=re.sub(r'inset:0','left:0;top:0;right:0;bottom:0',s)
    for k,v in re.findall(r'(--[\w]+):([^;}]+)',s): s=s.replace(f'var({k})',v)
    for _ in range(4):
        for k,v in re.findall(r'(--[\w]+):([^;}]+)',s): s=s.replace(f'var({k})',v)
    s=s.replace('0px,0px','0px'); s=re.sub(r'max-height:min\((\d+)%,(\d+)px\)',lambda m:f'max-height:{min(H*int(m[1])//100,int(m[2]))}px',s); s=re.sub(r'min\(100%,360px\)',f'{min(W-36,360)}px',s); s=s.replace('display:grid;place-items:center','display:flex;align-items:center;justify-content:center')
    s=s.replace('calc(-100% + 22px)','-78%')
    s=re.sub(r'calc\(([^()%]+)\)',lambda m:'%gpx'%eval(m[1].replace('px','')),s); s=re.sub(r'calc\(100%([^()]*)\)',lambda m:'%gpx'%(H+eval('0'+m[1].replace('px',''))),s)
    return re.sub(r'-webkit-[\w-]+:[^;}]+;?','',s)
for f in sys.argv[3:]:
    s=open(f+'.html').read(); s=re.sub(r'<style>(.*?)</style>',lambda m:'<style>'+css(m[1])+f'@page{{size:{W}px {H}px;margin:0}}html,body{{width:{W}px;height:{H}px}}#view{{width:{W}px!important;height:{H}px!important}}#fade{{display:none}}</style>',s,flags=re.S)
    s=re.sub(r'<(/?)button',r'<\1x-btn',s); s=re.sub(r'(?<![\w#.-])button(?=[\s{:\[,.])','x-btn',s)
    ic=dict((m[1],(m[2],m[3])) for m in re.finditer(r'<symbol id="([\w-]+)" viewBox="([^"]+)">(.*?)</symbol>',s,re.S))
    def icon(m):
        v,b=ic[m[1]]; return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}" width="24" height="24" style="width:24px;height:24px" fill="none" stroke="#f6efe0" stroke-width="1.7" stroke-linecap="round">{b}</svg>'
    s=re.sub(r'<svg><use href="#([\w-]+)"[^>]*>(?:</use>)?</svg>',icon,s); s=re.sub(r'<svg id="icons".*?</svg>\s*(?=<|$)','',s,flags=re.S)
    HTML(string=s,base_url='/home/user/valley/').write_pdf(f+'.pdf'); subprocess.run(['pdftoppm','-r','96','-f','1','-l','1','-png','-singlefile',f+'.pdf',f],check=True)
