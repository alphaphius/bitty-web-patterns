from pathlib import Path
import json, html, zipfile
root=Path(__file__).resolve().parents[1]
cards=json.loads((root/'catalog.json').read_text())
e=html.escape
parts=[]
for i,m in enumerate(cards,1):
 slug=m['slug']; assert slug.replace('-','').isalnum()
 src=root/'examples'/f'{slug}.html'; page=src.read_text()
 assert '<style>' in page and '<script>' in page and '<body>' in page
 css=page.split('<style>',1)[1].split('</style>',1)[0].strip()
 js=page.split('<script>',1)[1].split('</script>',1)[0].strip()
 markup=page.split('<body>',1)[1].split('</body>',1)[0].split('<script>',1)[0].strip()
 panes=''.join(f'<option value="{k}">{label}</option>' for k,label in [('full','HTML ครบชุด'),('html','HTML เฉพาะส่วน'),('css','CSS'),('js','JavaScript')])
 blocks=''.join(f'<pre data-code="{k}"{"" if k=="full" else " hidden"} tabindex="0"><code>{e(code)}</code></pre>' for k,code in [('full',page),('html',markup),('css',css),('js',js)])
 parts.append(f'''<article class="card" id="{e(slug)}">
 <div class="intro"><p class="overline">{i:02} / {e(m['category'])}</p><h2>{e(m['title'])}</h2><p>{e(m['description'])}</p></div>
 <iframe title="เดโม {e(m['title'])}" sandbox="allow-scripts" srcdoc="{e(page,quote=True)}" loading="lazy"></iframe>
 <div class="notes"><strong>ใช้เมื่อ</strong> {e(m['use'])}<br><strong>เลี่ยงเมื่อ</strong> {e(m['avoid'])} · <a href="{e(m['source'],quote=True)}">เว็บอ้างอิง</a></div>
 <details class="source"><summary>ดูโค้ด</summary><div class="source-tools"><label>ภาษา <select>{panes}</select></label><button type="button" data-copy>คัดลอก</button><a href="examples/{e(slug)}.html" download>ดาวน์โหลด HTML</a></div><p role="status" class="feedback"></p>{blocks}</details>
 </article>''')
page=(root/'tools'/'gallery.html').read_text().replace('<!-- PATTERNS -->','\n'.join(parts))
(root/'index.html').write_text(page)
