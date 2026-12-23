"""Builds assets/og.png, the link-preview card. Needs pillow, fonttools, brotli."""
import io
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
o=Image.new('RGB',(1200,630),(14,20,36))
def art(f,s): i=Image.open(f'assets/{f}.png').convert('RGBA'); return i.resize((i.width*s,i.height*s),0)
for t in('stars-far','stars-near'):
    s=art(t,2)
    for x in range(0,1200,s.width):
        for y in range(0,630,s.height): o.paste(s,(x,y),s)
m=art('moon-top',3); o.paste(m,(-1050,480),m)
o.paste(art('screens',3).crop((0,0,99,87)),(921,192)); n=art('nemala-desk',3); o.paste(n,(600,30),n)
def font(p,size,w=None):
    t=TTFont(p); t=instantiateVariableFont(t,{'wght':w}) if w else t; t.flavor=None; b=io.BytesIO(); t.save(b); b.seek(0); return ImageFont.truetype(b,size)
d=ImageDraw.Draw(o); F=font('assets/jersey-10.woff2',170)
d.text((70,70),'Harel',font=F,fill=(254,240,211)); d.text((70,190),'Ringel',font=F,fill=(254,240,211))
d.text((74,370),'I build things for the Golan,\nfor homes and for small businesses.',font=font('assets/rubik.woff2',27,500),fill=(165,211,230),spacing=8)
o.save('assets/og.png',optimize=True)
