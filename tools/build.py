from pathlib import Path
import json, html, re
root=Path(__file__).resolve().parents[1]
catalog=(root/'catalog.json').read_text()
def require_english(text, name, document=False):
 if re.search(r'[\u0e00-\u0e7f]', text) or (document and not re.search(r'<html\b[^>]*\blang="en"', text)):
  raise ValueError(f'{name} must use English copy and lang="en" for HTML documents')
require_english(catalog,'catalog.json')
cards=json.loads(catalog)
e=html.escape
groups={}
labels={'Buttons':'Buttons', 'Navigation':'Navigation', 'Animation':'Animation'}
order=list(labels)
def label(category):
 return labels.get(category,category)
def anchor(category):
 return 'group-'+category.lower().replace(' ','-')

for i,m in enumerate(cards,1):
 slug=m['slug']; assert slug.replace('-','').isalnum()
 src=root/'examples'/f'{slug}.html'; page=src.read_text()
 require_english(page,src.name,document=True)
 assert '<style>' in page and '<script>' in page and '<body>' in page
 css=page.split('<style>',1)[1].split('</style>',1)[0].strip()
 js=page.split('<script>',1)[1].split('</script>',1)[0].strip()
 markup=page.split('<body>',1)[1].split('</body>',1)[0].split('<script>',1)[0].strip()
 panes=''.join(f'<option value="{k}">{label}</option>' for k,label in [('full','Full HTML file'),('html','HTML markup'),('css','CSS'),('js','JavaScript')])
 blocks=''.join(f'<pre data-code="{k}"{"" if k=="full" else " hidden"} tabindex="0"><code>{e(code)}</code></pre>' for k,code in [('full',page),('html',markup),('css',css),('js',js)])
 observation=f"<p class='observation'><strong>Source observation</strong> {e(m['observation'])}</p>" if m.get('observation') else ''
 height=int(m.get('frameHeight',255))
 groups.setdefault(m['category'],[]).append((slug,m['title'],f'''<article class="card" id="{e(slug)}">
 <div class="intro"><p class="overline">{i:02} / {e(m['category'])}</p><h3>{e(m['title'])}</h3><p>{e(m['description'])}</p></div>
 <iframe title="Demo: {e(m['title'])}" sandbox="allow-scripts" srcdoc="{e(page,quote=True)}" loading="lazy" style="--frame-height:{height}px"></iframe>
 <div class="notes"><strong>Use when</strong> {e(m['use'])}<br><strong>Avoid when</strong> {e(m['avoid'])} · <a href="{e(m['source'],quote=True)}">Reference</a>{observation}</div>
 <details class="source"><summary>View code</summary><div class="source-tools"><label>Language <select>{panes}</select></label><button type="button" data-copy>Copy code</button><a href="examples/{e(slug)}.html" download>Download HTML</a></div><p role="status" class="feedback"></p>{blocks}</details>
 </article>'''))
categories=[c for c in order if c in groups]+[c for c in groups if c not in order]
nav=[]
sections=[]
for category in categories:
 entries=groups[category]
 cid=e(anchor(category),quote=True)
 nav.append(f'<a href="#{cid}">{e(label(category))} <span>{len(entries)}</span></a>')
 links=''.join(f'<li><a href="#{e(slug,quote=True)}">{e(title)}</a></li>' for slug,title,_ in entries)
 cards_in_group='\n'.join(card for _,_,card in entries)
 sections.append(f'''<section class="collection" id="{cid}" aria-labelledby="{cid}-title">
  <div class="collection-head"><h2 id="{cid}-title">{e(label(category))}</h2><p>{len(entries)} patterns</p></div>
  <ul class="jump" aria-label="Jump to a pattern">{links}</ul>
  <div class="grid">{cards_in_group}</div>
 </section>''')
template=(root/'tools'/'gallery.html').read_text()
require_english(template,'tools/gallery.html',document=True)
page=template.replace('<!-- CATEGORY LINKS -->',''.join(nav)).replace('<!-- PATTERNS -->','\n'.join(sections))
(root/'index.html').write_text(page)
