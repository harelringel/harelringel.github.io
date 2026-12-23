"""Builds the animated SVGs of the GitHub profile README from the site's pixel art.
Run from the repo root: python github-profile/build.py  (needs fonttools, brotli)
Text becomes outlines and images are embedded, because GitHub loads nothing from inside an SVG."""
import base64, random
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib.instancer import instantiateVariableFont
ROOT=Path(__file__).parent.parent; A=ROOT/'assets'; OUT=Path(__file__).parent/'assets'
J=TTFont(A/'jersey-10.woff2'); R=instantiateVariableFont(TTFont(A/'rubik.woff2'),{'wght':500})
def text(font,s,x,y,size,fill,anchor='start'):
    gs,cm,k=font.getGlyphSet(),font.getBestCmap(),size/font['head'].unitsPerEm; cx,o=0,[]
    for ch in s:
        g=cm[ord(ch)]; p=SVGPathPen(gs,ntos=lambda v:f'{v:.0f}'); gs[g].draw(p); d=p.getCommands()
        if d: o.append(f'<path transform="translate({cx})" d="{d}"/>')
        cx+=gs[g].width
    x-={'start':0,'middle':cx*k/2,'end':cx*k}[anchor]
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.4f} -{k:.4f})">{"".join(o)}</g>'
def img(name,x,y,w,h,extra=''):
    b=base64.b64encode((A/f'{name}.png').read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/png;base64,{b}" {extra}/>'
CSS='''image{image-rendering:pixelated}.t{animation:t 4s steps(3) infinite}@keyframes t{50%{opacity:.15}}
.s{animation:s 18s infinite}@media(prefers-reduced-motion:reduce){*{animation:none!important}.move{display:none}}'''
def stars(w,h,n,seed,clear):  # clear = the box where text sits
    r=random.Random(seed); o=[]
    for i in range(n):
        x,y=r.randrange(4,w-4,2),r.randrange(4,h-4,2); a,b,c2,d2=clear
        if a<x<c2 and b<y<d2: continue
        c=r.choice(['#fef0d3','#a5d3e6','#6e82a5','#50628a','#6e82a5']); big=i%6==0
        cls=f' class="t" style="animation-delay:-{r.random()*4:.1f}s"' if big else ''
        o.append(f'<path{cls} fill="{c}" d="M{x} {y}h2v2h-2z'+(f'm-2 0h2v2h-2zm4 0h2v2h-2zm-2-2h2v2h-2zm0 4h2v2h-2z' if big else '')+'"/>')
    return ''.join(o)
def svg(w,h,label,body,css=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><style>{css}{CSS}</style><clipPath id="r"><rect width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="#0e1424"/>{body}</g></svg>'
# Nemala's moving layers: x, y, width, height, frames, seconds, [(percent, frame)]. Same values as in styles.css
LIVE={'antennae': (26, 0, 62, 25, 3, 9, [(0, 0), (20, 1), (22.5, 0), (25, 1), (27.5, 0), (68, 2), (70.5, 0), (73, 2), (75.5, 0)]), 'arms': (18, 26, 88, 96, 8, 18, [(0, 0), (8, 1), (9, 2), (10, 1), (11, 0), (12, 2), (13, 1), (14, 0), (15, 2), (16, 0), (26, 3), (27.5, 4), (36, 3), (37.5, 0), (46, 2), (47, 1), (48, 0), (49, 1), (50, 2), (51, 0), (53, 1), (54, 0), (66, 5), (67.2, 6), (69.6, 7), (72, 6), (74.4, 7), (76.8, 6), (79.2, 5), (80.4, 0)]), 'steam': (58, 74, 22, 15, 3, 2.1, [(0, 0), (33, 1), (66, 2)]), 'lids': (30, 44, 48, 20, 3, 18, [(0, 0), (4, 1), (4.4, 2), (5.2, 1), (5.6, 0), (20, 1), (20.4, 2), (21.2, 1), (21.6, 0), (28, 1), (28.6, 2), (35, 1), (35.8, 0), (43, 1), (43.4, 2), (44.2, 1), (44.6, 0), (58, 1), (58.4, 2), (59.2, 1), (59.6, 0), (60.6, 1), (61, 2), (61.8, 1), (62.2, 0), (86, 1), (86.4, 2), (87.2, 1), (87.6, 0)])}
def desk(x,y,k):  # the monitor steps through the four product screens
    H=29*k; stops=''.join(f'{i*100/4:.3f}%,{(i+1)*100/4-.01:.3f}%{{transform:translateY({-i*H}px)}}' for i in range(4))
    s=f'<clipPath id="m"><rect x="{x+107*k}" y="{y+54*k}" width="{33*k}" height="{H}"/></clipPath><g clip-path="url(#m)"><g class="s">{img("screens",x+107*k,y+54*k,33*k,H*4)}</g></g>'
    css=f'@keyframes s{{{stops}}}'; s+=img('nemala-body',x,y,177*k,171*k)
    for n,(lx,ly,w,h,count,t,keys) in LIVE.items():
        s+=f'<svg x="{x+lx*k}" y="{y+ly*k}" width="{w*k}" height="{h*k}" viewBox="0 0 {w} {h}"><g class="{n}">{img("nemala-"+n,0,0,w,h*count)}</g></svg>'
        css+=f'.{n}{{animation:{n} {t}s step-end infinite{",gone 18s step-end infinite" if n=="steam" else ""}}}@keyframes {n}{{'+''.join(f'{p}%{{transform:translateY({-f*h}px)}}' for p,f in keys)+'}'
    return s,css+'@keyframes gone{0%{opacity:1}26%{opacity:0}37.5%{opacity:1}}'
def horizon_ant(w,cy,k,R=3200):
    f=lambda x:cy+6*k-10+((x-w/2)/k)**2/(2*R)*k
    d='M-30 %.0f'%f(-30)+''.join(' L%d %.0f'%(x,f(x)) for x in range(0,w+60,60))
    return f'<g class="move"><g transform="translate(-16 -10)">{img("ant",0,0,33,21)}</g><animateMotion dur="38s" repeatCount="indefinite" rotate="auto" path="{d}"/></g>'
LABEL='Harel Ringel. I build things for the Golan, for homes and for small businesses. Nemala, a blue pixel-art ant, works at an old computer on a cream moon while the monitor flips through products.'
def hero():
    k=2; d,c=desk(770,62,k); moon=img('moon-top',600-1100*k/2,372,1100*k,88*k)
    (OUT/'hero.svg').write_text(svg(1200,460,LABEL,stars(1200,380,140,4,(48,92,764,324))+moon+horizon_ant(1200,372,k)+d+text(J,'Harel Ringel',64,206,170,'#fef0d3')+text(R,'I build things for the Golan, for homes',68,268,31,'#a5d3e6')+text(R,'and for small businesses.',68,308,31,'#a5d3e6'),c),encoding='utf-8')
    d,c=desk(123,262,k); moon=img('moon-top',300-1100*k/2,572,1100*k,88*k)
    (OUT/'hero-mobile.svg').write_text(svg(600,680,LABEL,stars(600,570,100,7,(14,30,586,236))+moon+horizon_ant(600,572,k)+d+text(J,'Harel Ringel',300,132,128,'#fef0d3','middle')+text(R,'I build things for the Golan, for homes',300,186,28,'#a5d3e6','middle')+text(R,'and for small businesses.',300,222,28,'#a5d3e6','middle'),c),encoding='utf-8')
def card(n,id,name,w,h):
    k=3 if w<60 else 2; cx,cy=150,130; rx,ry=(w*k/2+26 if id!='agent' else 128),24; dur=12+n
    path=f'M{cx-rx:.0f} {cy}A{rx:.0f} {ry} -14 0 0 {cx+rx:.0f} {cy}A{rx:.0f} {ry} -14 0 0 {cx-rx:.0f} {cy}'
    def ant(front):
        vis=f'<animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>' if front else ''
        return f'<g class="move">{vis}<g transform="translate(-11 -7)">{img("ant",0,0,22,14)}</g><animateMotion dur="{dur}s" repeatCount="indefinite" rotate="auto" path="{path}"/></g>'
    b=stars(600,260,56,20+n,(276,86,596,178))+ant(0)+img(f'planet-{id}',cx-w*k/2,cy-h*k/2,w*k,h*k)+ant(1)+text(J,name,290,152,66,'#fef0d3')
    (OUT/f'{id}.svg').write_text(svg(600,260,f'{name}: a pixel-art planet with an ant in orbit',b),encoding='utf-8')
if __name__=='__main__':
    hero()
    for n,a in enumerate([('golana','Golana',92,92),('nemala','Nemala',84,84),('agent','NemalaAgent',124,64),('foyer','Foyer',72,72)]): card(n,*a)
