from pathlib import Path
import json,hashlib,html,re,ast,datetime
from html.parser import HTMLParser
B=Path(r'V:\TurkTokenizer\Deneyler\P136-PLAN-20261125')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=read(B/'protocol.json');check=read(B/'PLAN-KONTROL.json');selection=read(B/'secim-listesi.json');archive=read(B/'arsiv-secimi.json')
assert check['status']=='PASS_PLAN_ONLY' and p['authorized_now']['model_inference'] is False and p['authorized_now']['training'] is False
assert len(selection['main_order'])==1024 and p['budget']['main_calls']==2048 and p['budget']['total_model_calls_future']==2112
assert archive['unique_saved_inputs']==736 and archive['planned_comparisons']==752
assert not (B/'BASLAT.cmd').exists() and not (B/'data').exists() and not (B/'results').exists()
for f in B.glob('*.py'):ast.parse(f.read_text(encoding='utf-8-sig'))
text=(B/'DENEY-PLANI.txt').read_text(encoding='utf-8-sig')
assert all(s in text for s in ['2.112','1.024','736','752','512','UNKNOWN','24/24','çıkarım ve eğitim başlamadı'])
esc=lambda x:html.escape(str(x))
def table(headers,rows):return '<table><thead><tr>'+''.join('<th>'+esc(s)+'</th>' for s in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(s)+'</td>' for s in row)+'</tr>' for row in rows)+'</tbody></table>'
budget=table(['Bölüm','Şıklı kayıt','Görünüm','Gelecek çağrı'],[['Geniş görülmüş regresyon',768,2,1536],['Tam 24 şık sırası',96,2,192],['Yerel koruma ve büyük harf',160,2,320],['Başlangıç / bitiş kontrolleri','16 × 2',2,64],['Toplam','1.024 ana + kontroller','SF / P0G0','2.112']])
views=table(['Görünüm','Sabit kalan','Değişen'],[['SF','Mevcut N; donmuş SF yönergesi ve kaynak çözümü','Yok: referans'],['P0G0','Aynı N, soru, şıklar, olay/rol, açık sahip yokluğu','Yalnız görünen kaynak aralığı ve G0_kök notu kaldırılır']])
body=[]
for i,block in enumerate(re.split(r'\n\s*\n',text.strip())):
 lines=block.splitlines()
 if i==0:
  body.append('<h1>'+esc(lines[0])+'</h1><p class="status">'+esc(' · '.join(lines[1:]))+'</p><p>İki sabit görünüm; bütün eski kimlikler korunur. P133’ün 288 sorusu geniş 768’in içinde olduğundan ikinci kez eklenmez. Şu anda yalnız plan hazır.</p>'+budget+views);continue
 if re.match(r'^\d+\. ',lines[0]):body.append('<h2>'+esc(lines.pop(0))+'</h2>')
 body.extend('<p>'+esc(line)+'</p>' for line in lines)
page='<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P136 — Geniş regresyon ve 24 şık pilot planı</title><style>body{margin:0;background:#f3f6f8;color:#183043;font:16px/1.65 system-ui,sans-serif}main{max-width:1100px;margin:24px auto;padding:28px;background:white}h1{line-height:1.3}h2{margin-top:36px;border-bottom:1px solid #ccd7e1;padding-bottom:8px}.status{background:#e8f2ed;padding:14px;font-weight:600}table{width:100%;border-collapse:collapse;margin:20px 0}th,td{border:1px solid #ccd7e1;padding:9px;text-align:left}th{background:#edf3f7}p{overflow-wrap:anywhere}@media print{body,main{background:white;margin:0;padding:0}tr{break-inside:avoid}}</style></head><body><main>'+''.join(body)+'</main></body></html>'
(B/'DENEY-PLANI.html').write_text(page,encoding='utf-8')
class QA(HTMLParser):
 def __init__(self):super().__init__();self.tables=0;self.sections=0
 def handle_starttag(self,t,a):
  if t=='table':self.tables+=1
  if t=='h2':self.sections+=1
qa=QA();qa.feed(page);assert (qa.sections,qa.tables)==(10,2)
for f in B.iterdir():
 if f.is_file():assert '\ufffd' not in f.read_text(encoding='utf-8-sig'),f.name
receipt=dict(status='PLAN_COMPLETE_NO_EXECUTION',at=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={f.name:sha(f) for f in sorted(B.iterdir()) if f.is_file() and f.name not in ['plan-makbuzu.json','tamamlama-makbuzu.json']},HTML_QA={'sections':qa.sections,'tables':qa.tables},new_model_calls=0,new_native_calls=0,optimizer_steps=0)
(B/'plan-makbuzu.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='PLAN_COMPLETE',files=len(receipt['files_sha256']),html_sections=qa.sections,html_tables=qa.tables,new_model_calls=0,new_native_calls=0,optimizer_steps=0),ensure_ascii=False))
