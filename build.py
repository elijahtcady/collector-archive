"""Generate static GitHub Pages files with Python 3.9+ and Pandoc."""
import argparse
from html import escape, unescape
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from gallery import gallery_html

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
config = json.loads((ROOT / 'site.json').read_text())
base = config['base_url'].rstrip('/') + '/'
parser = argparse.ArgumentParser()
parser.add_argument('--release', action='store_true', help='Enable indexing for an approved public build.')
release = parser.parse_args().release
if urlsplit(base).scheme != 'https' or not urlsplit(base).netloc:
    raise ValueError('Set base_url to the final HTTPS Pages address.')
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / 'assets', OUT / 'assets')
pages = {}
articles = {}
indexable = []
name = 'Elijah T. Cady'
study = {'pokemon':'Pokémon', 'magic':'Magic: The Gathering', 'grading':'Grading & market'}
tags = {'black-label':'Beckett', 'population-scarcity':'Pokémon', 'grading-services':'Grading', 'stamped-ex-era':'Pokémon', 'reserved-list':'Magic', 'condition-and-history':'Market research', 'preserving-cards':'Preservation', 'market-and-population':'Market research'}
def filename(key):
    return key + '.html'
def canonical(key):
    return base + ('' if key == 'index' else filename(key))
def plain(value):
    return ' '.join(unescape(re.sub('<[^>]*>', '', value)).split())
def md_html(source):
    return subprocess.run(['pandoc','--from','markdown-raw_html','--to','html5','--wrap=none'],input=source,text=True,check=True,capture_output=True).stdout
def img(key, alt):
    return f'<img src="assets/{key}.webp" alt="{alt}" loading="lazy" decoding="async">'
def link(key, label, current='', cls=''):
    active = ' aria-current="page"' if current == key else ''
    return f'<a class="{cls}" href="{filename(key)}"{active}>{escape(label)}</a>'
def list_rows(keys):
    result = []
    for key in keys:
        title, excerpt, _, _ = articles[key]
        result.append(f'<a class="row" href="{filename(key)}"><small>{escape(tags.get(key,"Journal"))}</small><strong>{escape(title)}</strong><span>Read article</span></a>')
    return '<div class="rows">' + ''.join(result) + '</div>'

def read_document(path):
    text = path.read_text().strip()
    heading, body = text.split('\n',1)
    if not heading.startswith('# '):
        raise ValueError(f'Expected title in {path.name}')
    content = md_html(body)
    paragraph = re.search(r'<p>(.*?)</p>',content,re.S)
    excerpt = plain(paragraph.group(1)) if paragraph else ''
    heads = re.findall(r'<h2 id="([^"]+)">(.+?)</h2>',content,re.S)
    toc = ''.join(f'<a href="#{anchor}">{escape(plain(label))}</a>' for anchor,label in heads)
    reading = f'<div class="reading"><aside class="toc"><strong>On this page</strong>{toc}</aside><div class="prose">{content}</div></div>'
    return heading[2:].strip(),excerpt,reading,heads

for path in sorted((ROOT/'content/articles').glob('*.md')):
    if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',path.stem) or path.stem in {'index','journal','collection','contact','about','pokemon','magic','grading','ampharos'}:
        raise ValueError(f'Choose a unique lowercase article filename: {path}')
    articles[path.stem] = read_document(path)

def header(current):
    studies = ''.join(link(k,v,current) for k,v in study.items())
    return f'''<a class="skip" href="#main">Skip to content</a><header class="mast"><div class="shell bar"><a class="brand" href="index.html" aria-label="Elijah T. Cady, home"><span class="sig" aria-hidden="true">E</span><span>Elijah T. Cady<small>Collector archive</small></span></a><button class="toggle" aria-controls="main-nav" aria-expanded="false">Menu</button><nav id="main-nav" aria-label="Primary">{link('index','Home',current)}<details class="drop"><summary>Field guides</summary><div>{studies}</div></details>{link('collection','Showcase',current)}{link('journal','Journal',current)}{link('about','About',current)}{link('contact','Contact',current)}</nav></div></header>'''

tiles = [
    ('pokemon','Pokémon','A set stamp, a foil pattern, a different printing.','Original card illustration of a teal serpent amid gold waves'),
    ('magic','Magic: The Gathering','Early editions, iconic artwork and print history.','Original fantasy card illustration of a violet water lily'),
    ('grading','Grading & market','Read the label, the population and the sale.','Illustration of a loupe over an engraved celestial card')]
tile_html = ''.join(f'<a class="tile" href="{k}.html">{img(k,a)}<div class="text"><h3>{escape(t)}</h3><p>{d}</p></div></a>' for k,t,d,a in tiles)
home = f'''<section class="hero"><figure class="hero-art"><img src="assets/hero.webp" alt="Original illustration of an atlas moth in iridescent foil on a dark card" fetchpriority="high" width="1448" height="1086"><figcaption>Original foil study · Atlas moth</figcaption></figure><div class="shell"><div class="hero-copy"><p class="eyebrow">Elijah T. Cady · Trading cards</p><h1>The Collector’s<br><em>Archive.</em></h1><p>A collector’s field guide to rare trading cards, the art of grading and the history behind each printing.</p><div class="actions">{link('journal','Explore the journal',cls='button')}{link('about','Meet the collector',cls='under')}</div></div></div></section>
<div class="shell"><section class="section"><div class="section-head"><div><p class="eyebrow">Field guides</p><h2>Explore the archive</h2></div></div><div class="tiles">{tile_html}</div><p class="small" style="margin-top:10px">Original illustrations accompany the field guides.</p></section>
<section class="section"><div class="feature"><div><p class="eyebrow">Featured card study</p><h2>Ampharos, EX Unseen Forces</h2></div><div><p>One collector number, two foil treatments. Follow the expansion stamp from the printed card to the grading record and auction archive.</p><div class="actions">{link('ampharos','Read the card study',cls='button')}</div></div></div></section>
<section class="section"><div class="section-head"><h2>From the journal</h2>{link('journal','All articles',cls='under')}</div>{list_rows(k for k in ('black-label','stamped-ex-era','reserved-list') if k in articles)}</section></div>'''
pages['index'] = ('The Collector’s Archive','Explore rare trading cards with Elijah T. Cady, from vintage Pokémon and early Magic to grading, artwork and auction research.',home,'',None)
for key in ['about','pokemon','magic','grading','ampharos']:
    title,description,body,_ = read_document(ROOT/f'content/{key}.md')
    if key=='pokemon':
        body += '<div class="actions">'+link('ampharos','Read the Ampharos study',cls='button')+'</div>'
    if key=='about' and config['professional_url']:
        body += f'<p><a href="{escape(config["professional_url"])}">Elijah’s professional website</a></p>'
    pages[key] = (title,description,body,{'about':'Collector profile','ampharos':'Featured card study'}.get(key,'Field guide'),'pokemon' if key=='ampharos' else None)
for key,(title,excerpt,body,_) in articles.items():
    pages[key] = (title,excerpt,body,tags.get(key,'Collector journal'),'journal')
journal_keys = list(dict.fromkeys([k for k in tags if k in articles]+list(articles)))
pages['journal'] = ('Collector journal','Essays on condition, scarcity and the decisions that go into identifying, grading and comparing trading cards.',list_rows(journal_keys),'Writing & research',None)
pages['collection'] = ('Collection showcase','A catalog of confirmed personal holdings, with room for photographs, printing details, grades and collector notes.',gallery_html(),'Personal catalog',None)
if config['public_contact_url']:
    contact = f'<div class="contact"><h2>Collector correspondence</h2><p>Open a public conversation on GitHub for card identifications, research corrections or industry inquiries. Include the card’s set and collector number when relevant. Keep personal contact details out of your post.</p><div class="actions"><a class="button" href="{escape(config["public_contact_url"])}">Start a public inquiry on GitHub</a></div></div>'
else:
    contact = '''<form id="inquiry" class="contact"><h2>Prepare an inquiry</h2><p>For a card identification, include the set, collector number, language and finish. For a source correction, include the article title and supporting record.</p><p class="small">Preview mode. Save a draft locally. Message delivery will open when a collector contact channel is connected.</p><label>Topic<select name="topic"><option>Card identification</option><option>Research correction</option><option>Collector networking</option><option>Industry inquiry</option></select></label><label>Your message<textarea name="message" rows="5" required></textarea></label><button class="button">Save inquiry draft</button><output aria-live="polite"></output></form>'''
pages['contact'] = ('Contact','Collector correspondence, industry connections and source corrections for Elijah T. Cady’s trading card archive.',contact,'Correspondence',None)

for key,(title,description,body,kicker,parent) in pages.items():
    url = canonical(key)
    route = ['index'] + ([parent] if parent else []) + ([] if key=='index' else [key])
    crumb_names = ['Home' if part=='index' else pages[part][0] for part in route]
    crumb = ' <span aria-hidden="true">/</span> '.join(link(part,label) if part!=key else escape(label) for part,label in zip(route,crumb_names))
    desc = (description[:154].rsplit(' ',1)[0]+'…') if len(description)>155 else description
    person = {'@type':'Person','@id':canonical('about')+'#collector','name':'Elijah T. Cady','alternateName':['Elijah Tousignant Cady','Eli Cady','Elijah Cady'],'url':canonical('about'),'knowsAbout':['Trading cards','Pokémon Trading Card Game','Magic: The Gathering','Trading card grading']}
    is_article = key in articles or key=='ampharos'
    item = {'@type':'Article' if is_article else 'ProfilePage' if key=='about' else 'WebPage','@id':url+'#page','url':url,'name':title,'description':desc}
    if is_article:
        item.update(headline=title,author={'@id':person['@id']},mainEntityOfPage=url)
    if key=='about':
        item['mainEntity']={'@id':person['@id']}
    crumbs = {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':label,'item':canonical(part)} for i,(part,label) in enumerate(zip(route,crumb_names),1)]}
    graph = json.dumps({'@context':'https://schema.org','@graph':[person,item,crumbs]},ensure_ascii=False).replace('<','\\u003c')
    verify = ''.join(f'<meta name="{tag}" content="{escape(config[field])}">' for field,tag in [('google_verification','google-site-verification'),('bing_verification','msvalidate.01')] if config[field])
    heading = f'<nav class="crumb" aria-label="Breadcrumb">{crumb}</nav><header class="pagehead"><p class="eyebrow">{escape(kicker)}</p><h1>{escape(title)}</h1>'
    if key in ('collection','journal','contact'):
        heading += f'<p class="lead">{escape(description)}</p>'
    inner = body if key=='index' else f'<div class="shell">{heading}</header>{body}<div class="section"></div></div>'
    full_title = f'{title} | Elijah T. Cady · Trading Cards'
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(full_title)}</title><meta name="description" content="{escape(desc)}"><meta name="robots" content="{'index,follow' if release else 'noindex,nofollow'}">{verify}<link rel="canonical" href="{url}"><meta property="og:title" content="{escape(full_title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:type" content="{'article' if is_article else 'website'}"><meta property="og:url" content="{url}"><meta property="og:image" content="{base}assets/hero.webp"><meta property="og:image:alt" content="Original atlas moth foil card illustration"><meta name="theme-color" content="#101111"><link rel="stylesheet" href="assets/style.css"><script type="application/ld+json">{graph}</script><script src="assets/site.js" defer></script></head><body>{header(key)}<main id="main">{inner}</main><footer class="end"><div class="shell"><span>Elijah T. Cady · Collector Archive</span><nav aria-label="Footer">{link('collection','Showcase')}{link('about','About the collector')}{link('contact','Contact')}</nav></div></footer></body></html>'''
    (OUT/filename(key)).write_text(html)
    indexable.append(url)
xml = ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for url in indexable:
    ET.SubElement(ET.SubElement(xml,'url'),'loc').text=url
ET.ElementTree(xml).write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(OUT/'robots.txt').write_text('User-agent: *\n'+('Allow: /\nSitemap: '+base+'sitemap.xml\n' if release else 'Disallow: /\n'))
(OUT/'.nojekyll').touch()
print(f'Built {len(pages)} static pages in {OUT}. Indexing enabled: {release}')
