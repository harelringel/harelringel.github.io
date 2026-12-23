"""Writes README.md. The product text comes from resume.json, so the site and the profile stay in step."""
import json
from pathlib import Path
H=Path(__file__).parent; d=json.loads((H.parent/'resume.json').read_text(encoding='utf-8')); c=d['contact']
def cell(p):
    return f'<td width="50%" valign="top"><a href="{p["link"]}"><img src="assets/{p["id"]}.svg" width="100%" alt="{p["name"]}, drawn as a pixel-art planet with an ant in orbit"></a><br><b><a href="{p["link"]}">{p["name"]}</a></b> &nbsp;{p["status"]}<br>{p["description"]}</td>'
P=d['products']; rows='\n'.join('<tr>\n'+cell(P[i])+'\n'+cell(P[i+1])+'\n</tr>' for i in range(0,len(P),2))
(H/'README.md').write_text(f'''<a href="https://harelringel.github.io"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.svg"><img src="assets/hero.svg" width="100%" alt="Harel Ringel. I build things for the Golan, for homes and for small businesses. Nemala, a blue pixel-art ant, works at an old computer on a cream moon."></picture></a>

I'm the founder of [Nemala]({c["nemala"]}), a small studio in Israel named after the ant at the desk. I take work that repeats and make it run by itself.

**[My site](https://harelringel.github.io)** &nbsp;·&nbsp; **[LinkedIn]({c["linkedin"]})** &nbsp;·&nbsp; **[{c["email"]}](mailto:{c["email"]})**

## What I'm building

<table>
{rows}
</table>

## What I build with

{"<br>".join(f"**{k}:** {v}" for k,v in d["skills"].items() if k!="Languages")}
''',encoding='utf-8',newline='\n')
