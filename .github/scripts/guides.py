"""Render plain text only. The remote feed cannot supply markup, destinations or file names."""
from datetime import date
from pathlib import Path
from html import escape
import json, re, urllib.request

ROOT='https://www.clearviewscreensllc.com'
FEED='https://growth-engine-platform.onrender.com/api/guides'
OUT=Path('guides')
def clean(value):
    if not isinstance(value,str) or re.search(r'[<>]|https?:|www\.|\[|\]|\$|\d{3}[-. ]\d{3}',value,re.I):
        raise ValueError('Unexpected formatting or commercial claim')
    return escape(value.strip())

def page(title,desc,path,body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{ROOT}{path}">
<style>body{{margin:0;color:#17334a;background:#f6fafb;font:18px/1.65 system-ui}}header{{background:#073b50;padding:20px}}header a{{color:white}}main,nav{{max-width:720px;margin:auto}}main{{padding:35px 22px}}h1,h2{{line-height:1.15}}h1{{font-size:clamp(32px,6vw,48px)}}h2{{margin-top:36px;font-size:25px}}a{{color:#00685e}}article{{padding:16px 0;border-bottom:1px solid #c4d9dd}}.call{{display:inline-block;background:#00685e;color:white;padding:12px 20px;border-radius:8px}}</style></head>
<body><header><nav><a href="/">ClearView Screens LLC</a> · <a href="/guides/">Homeowner guides</a></nav></header>
<main><h1>{title}</h1>{body}<p><a class="call" href="tel:+19413361836">Call ClearView · (941) 336-1836</a></p></main></body></html>"""

def render(items):
    if not items:return
    OUT.mkdir(exist_ok=True)
    for item in items:
        day=date.fromisoformat(item['day']).isoformat()
        target=OUT/(day+'.html')
        refresh=item.get("refresh") is True
        if target.exists() and (not refresh or 'data-optimized="1"' in target.read_text()):continue
        service=item['service']
        if not re.fullmatch(r'/[a-z0-9-]+\.html',service) or not Path(service[1:]).is_file():raise ValueError('Missing service page')
        title,desc=clean(item['title']),clean(item['description'])
        if not 20<=len(title)<=95 or not 65<=len(desc)<=200 or len(item['sections'])!=3:raise ValueError('Invalid article structure')
        body=f'<time>{day}</time><p>{desc}</p>'
        for section in item['sections']:
            body+=f"<h2>{clean(section['heading'])}</h2><p>{clean(section['text'])}</p>"
        if len(body.split())<180:raise ValueError('Incomplete article')
        body+=f'<p><a href="{service}">Explore {service[1:-5].replace("-"," ")}</a></p>'
        original=page(title,desc,'/guides/'+target.name,body)
        if not refresh:
            target.write_text(original)
            continue
        # Never overwrite a page changed by its owner.
        if target.exists() and target.read_text()!=original: continue
        headings=[clean(section['heading']) for section in item['sections']]
        toc='<nav data-optimized="1" aria-label="In this guide"><strong>In this guide</strong><ol>'
        for i,h in enumerate(headings):
            toc+=f'<li><a href="#section-{i}">{h}</a></li>'
            body=body.replace(f'<h2>{h}</h2>',f'<h2 id="section-{i}">{h}</h2>',1)
        body=toc+'</ol></nav>'+body
        short=title.split(':')[0].strip()
        if len(short)<23:short=title
        search_title=short+' | ClearView' if len(short)<=52 else short
        summary=desc if len(desc)>145 else desc+' Read the guide.'
        updated=page(title,summary,'/guides/'+target.name,body)
        target.write_text(updated.replace(f'<title>{title}</title>',f'<title>{search_title}</title>'))
    links=''
    sitemap=Path('sitemap.xml').read_text()
    for guide in sorted(OUT.glob('20??-??-??.html'),reverse=True):
        title=re.search('<h1>(.*?)</h1>',guide.read_text())[1]
        links+=f'<article><time>{guide.stem}</time><h2><a href="/guides/{guide.name}">{title}</a></h2></article>'
        for path in ['/guides/','/guides/'+guide.name]:
            if ROOT+path+'<' not in sitemap:sitemap=sitemap.replace('</urlset>',f'  <url><loc>{ROOT}{path}</loc></url>\n</urlset>')
    (OUT/'index.html').write_text(page('ClearView homeowner guides','Practical answers for Florida homeowners about pool enclosures, screen repairs and maintenance.','/guides/',links))
    Path('sitemap.xml').write_text(sitemap)
    home=Path('index.html').read_text()
    if 'href="/guides/"' not in home:
        assert '</main>' in home
        Path('index.html').write_text(home.replace('</main>','<section><h2>Homeowner guides</h2><a href="/guides/">Read our screen repair and maintenance guides →</a></section>\n  </main>',1))

if __name__=='__main__':
    with urllib.request.urlopen(FEED,timeout=90) as response:render(json.loads(response.read(1000000)))
