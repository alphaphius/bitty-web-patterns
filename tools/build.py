from pathlib import Path
import json, html, zipfile
root=Path(__file__).resolve().parents[1]
cards=json.loads((root/'catalog.json').read_text())
e=html.escape
groups={}
labels={'Buttons':'คลังปุ่ม', 'Navigation':'เมนูและการนำทาง', 'Animation':'แอนิเมชัน'}
order=list(labels)
def label(category):
 return labels.get(category,category)
def anchor(category):
 return 'group-'+category.lower().replace(' ','-')

for i,m in enumerate(cards,1):
 slug=m['slug']; assert slug.replace('-','').isalnum()
 src=root/'examples'/f'{slug}.html'; page=src.read_text()
 assert '<style>' in page and '<script>' in page and '<body>' in page
 css=page.split('<style>',1)[1].split('</style>',1)[0].strip()
 js=page.split('<script>',1)[1].split('</script>',1)[0].strip()
 markup=page.split('<body>',1)[1].split('</body>',1)[0].split('<script>',1)[0].strip()
 panes=''.join(f'<option value="{k}">{label}</option>' for k,label in [('full','HTML ครบชุด'),('html','HTML เฉพาะส่วน'),('css','CSS'),('js','JavaScript')])
 blocks=''.join(f'<pre data-code="{k}"{"" if k=="full" else " hidden"} tabindex="0"><code>{e(code)}</code></pre>' for k,code in [('full',page),('html',markup),('css',css),('js',js)])
 observation=f"<p class='observation'><strong>ถอดจากต้นแบบ</strong> {e(m['observation'])}</p>" if m.get('observation') else ''
 height=int(m.get('frameHeight',255))
 groups.setdefault(m['category'],[]).append((slug,m['title'],f'''<article class="card" id="{e(slug)}">
 <div class="intro"><p class="overline">{i:02} / {e(m['category'])}</p><h3>{e(m['title'])}</h3><p>{e(m['description'])}</p></div>
 <iframe title="เดโม {e(m['title'])}" sandbox="allow-scripts" srcdoc="{e(page,quote=True)}" loading="lazy" style="--frame-height:{height}px"></iframe>
 <div class="notes"><strong>ใช้เมื่อ</strong> {e(m['use'])}<br><strong>เลี่ยงเมื่อ</strong> {e(m['avoid'])} · <a href="{e(m['source'],quote=True)}">เว็บอ้างอิง</a>{observation}</div>
 <details class="source"><summary>ดูโค้ด</summary><div class="source-tools"><label>ภาษา <select>{panes}</select></label><button type="button" data-copy>คัดลอก</button><a href="examples/{e(slug)}.html" download>ดาวน์โหลด HTML</a></div><p role="status" class="feedback"></p>{blocks}</details>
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
  <div class="collection-head"><h2 id="{cid}-title">{e(label(category))}</h2><p>{len(entries)} เดโม</p></div>
  <ul class="jump" aria-label="เลือกเดโม">{links}</ul>
  <div class="grid">{cards_in_group}</div>
 </section>''')
page=(root/'tools'/'gallery.html').read_text().replace('<!-- CATEGORY LINKS -->',''.join(nav)).replace('<!-- PATTERNS -->','\n'.join(sections))
(root/'index.html').write_text(page)
