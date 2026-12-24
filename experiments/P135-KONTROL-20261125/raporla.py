from pathlib import Path
import json,html,hashlib,datetime
from html.parser import HTMLParser
B=Path(r'V:\TurkTokenizer\Deneyler\P135-KONTROL-20261125');RUN=B.parent/'P135-20261125'
r=json.loads((B/'inceleme.json').read_text(encoding='utf-8'));rr=[json.loads(s) for s in (RUN/'results/all-256-questions.jsonl').read_text(encoding='utf-8').splitlines()];idx={x['id']:x for x in rr};V=['SF','P0','G0','P0G0'];esc=lambda x:html.escape(str(x))
def table(headers,rows):return '<table><thead><tr>'+''.join('<th>'+esc(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'
def textfile(name,lines):(B/name).write_text('\n'.join(lines)+'\n',encoding='utf-8')
lines=['P135 — Sonuç kontrolü ve yorum','25 Kasım 2026; yalnız kayıt incelemesi. Yeni model/native çağrısı ve eğitim 0.','',
'TEKNİK KONTROL',
'Koşu COMPLETE: 816 çağrı, yaklaşık 97,9 saniye model koşusu; eğitim 0. 16 sentinel çifti ve 144 benzersiz eski SF girdisindeki 160 arşiv karşılaştırması tam eşit. 800 benzersiz fiziksel girdi, 16 tekrar; bütün 816 maske/konum/token kimliği kaydedilmiş çıktılarla doğrulandı.',
'256 sonuç kaydı, 1.088 faktör kenarı ve 320 etkileşim karesi yalnız kaydedilmiş tahminlerden yeniden hesaplandı; paket raporuyla aynı. 591 kaynak pini ve P21 kilidindeki 166 dosya değişmedi. Modelin kayıtlı başlangıç/bitiş ağırlık kimliği aynı; checkpoint dosyasının özeti doğrulandı. Eski sonuçların üzerine yazılmadı.','',
'ORTAK 176 KAYITTA GÖSTERİM KARŞILAŞTIRMASI',
'SF: 150/176. P0: 158/176, SF’ye göre 9 düzelen / 1 bozulan. G0: 150/176, 2 düzelen / 2 bozulan. P0G0: 166/176, 16 düzelen / 0 bozulan.',
'P0 görünen kaynak aralıklarını, G0 yalnız G0_kök notunu, P0G0 ikisini kaldırır. Native G0 analizi veya sözlük değişmez. P0G0, P0’a göre de 8 düzelen/0 bozulan; G0’a göre 16 düzelen/0 bozulan. Bu kümede öne çıkan aday P0G0’dır.',
'Üç değişik görünüm de önceden yazılmış dar adaylık ölçütünü geçer; bu üretim kabulü değildir. G0 toplam kazanç sağlamadı; P0 bir, G0 iki yeni özne kaybı oluşturdu. P0G0’da yeni kayıp yok.',
'Eski 128 tanıda SF/P0/G0/P0G0 = 120/124/121/125. Yeni 48 büyük harf varyantında =30/34/29/41. P0G0 eski sekiz SF hatasının beşini düzeltti; üçü kaldı. K’nin eski ek kaybı kaydında SF ve üç yeni görünüm doğru; K bu koşuda yeniden ölçülmedi.',
'Koruma grupları her görünümde aynı: sahip-var özne 32/32, sahip-var sorusu 32/32, sahip-yok sorusu 32/32. Sahip-yok olayındaki özne grubunda SF/P0/G0/P0G0 =54/62/54/70, payda 80. Bu 80’in 16 yazar karşıtı bütün görünümlerde doğru; hatalar ressam grubunda.',
'SF’nin ayrıca 80 farklı şık girdisi vardır. Tüm SF 256 kaydıyla diğer kolların 176 kaydı doğrudan karşılaştırılmaz. Buradaki tablo yalnız ortak 176 kayıttır; bunlar bağımsız 176 anlamsal örnek değildir.','',
'DİZİLİŞ VE BÜYÜK HARF',
'P0G0’daki 32 diziliş çiftinin tamamında büyük harfler, soru ve şıklar sabit; ham cümle satırı dışında metin aynı. Aktif token sayısı ve soru/A/B/C/D/cevap konumları da aynı. VSO→SVO, yani özneyi başa alma, 8 düzelen/0 bozulan verdi. VSO 23/32, SVO 31/32; resim 7/16→15/16, tahta 16/16→16/16. Sıra etkisi yalnız görünür aralık/aday notu veya baş harf değişiminden ibaret değildir.',
'Bu eşli sonuç kaynak sözcük sırasının etkisine kanıttır; modelin iç dikkat veya öğrenilmiş kuralını açıklamaz. Eski doğal SF diziliş farkı ise büyük harf ve gösterimi de değiştirdiği için ayrıca karışık karşıt olarak kalır.',
'P0G0’da ressam→Ressam 32 eşte 0 düzelen/2 bozulan; sildi→Sildi 1 düzelen/1 bozulan. Özne büyük harfi karşıtlarının hiçbirinde token konumları eşit değil; bunu harf biçiminin uzunluktan arınmış etkisi sayamayız. Fiil büyük harfi karşıtlarının 32’sinde de token konumları eşit. Büyük harf tek başına genel çözüm değil.',
'Gösterim alanlarını kaldırmak aktif uzunluğu ve aşağı akış token konumlarını değiştirir. P0/G0/P0G0 kazanımları toplam sunum değişiminin etkisidir; yalnız metadata anlamına nedensellik yüklenmez. P0G0’ın birlikte kaldırma kazancı +16, P0’ın +8 ve G0’ın 0 toplamından daha büyüktür; etkileşim vardır, ancak nedenin yalnız anlamsal olduğu kanıtlanmaz.','',
'24 ŞIK DÜZENİ — YALNIZ SF',
'Sildi ressam resmi.: 2/24; Ressam sildi resmi.: 11/24; Sildi ressam tahtayı.: 20/24; Ressam sildi tahtayı.: 24/24. Toplam 57/96; bütün yanlış cevaplar Belirtilmedi.',
'Resim/SVO grubunda Belirtilmedi A’da iken 0/6, D’de iken 6/6 doğru. Ancak aynı anda kalan seçeneklerin kullanılabilir konumları da değişir; bu tek başına evrensel bir harf kuralı değildir. Resim/VSO’da ressam A’da olsa bile 0/6 doğru; nesne/dizilişle etkileşim var.',
'Ressam ve Belirtilmedi yerleri sabitken yalnız yazar/memur sırasının değiştiği 48 çiftten üçünde cevap değişti: resim/SVO’da bir; tahta/VSO’da iki. Demek ki yalnız doğru şıkkın ve yokluk şıkkının harfi değil, diğer seçeneklerin sırası da etkiliyor.',
'Bu 24 düzen P0G0’da çalıştırılmadı. P0G0’ın şık sırasına dayanıklı olduğu veya 24/24 olacağı sonucu çıkarılamaz. En iyi düzeni seçip başarı ilan etmek bu pilotun kararı değildir.','',
'KALAN 10 P0G0 HATASI',
'Tamamı ressam–resim–sahip-yok özne sorusu; model ressam yerine Belirtilmedi seçiyor. Dokuzu VSO, biri SVO. R1 dört, R2 beş, R0 bir hata; R3’te hata yok. Bunlar dört döndürmedeki desenlerdir, bütün 24 düzenin deseni değildir.',
'On kaydın tamamında doğru olay C3, soru rolü SUBJECT, alan SOURCE_FIELD/VAR ve D cevabı doğru. Açık sahip yokluğu bilgisi korunuyor. Bu on kayıtta dört görünümün hepsi yanlış; P0G0’a özgü yeni hata yok. Hata kartları 10-KALAN-HATA.txt ve HTML içinde.',
'Üç skor eşitliği var: SF’de perm:resim:SVO:P06 ve perm:tahta:VSO:P17; G0’da diag:C03:VSO:subject:R1. Hepsinde donmuş ilk maksimum kuralı uygulanmış. P0G0’ın on kalan hatasında skor eşitliği yok. Marjlar kalibre güven değildir.','',
'YOL HARİTASI',
'SF kararlı deney referansı olarak kalsın. P0G0, bu tanıda kayıpsız kazanç sağlayan gösterim adayı olarak sonraki incelemede esas alınabilir; P21 veya N ağırlıkları değiştirilmez.',
'Sonraki ayrı pilot planında P0G0’ın bütün 24 şık düzeni ve daha geniş görülmüş regresyon üzerinde sınanması uygun. P135 eski 288 soruyu yeniden ölçmedi; yeni gösterimin geniş regresyon güvenliği henüz bilinmiyor. Mevcut kalan on resim hatası ve doğru karşıtları da izlenmeli; sahip yokluğu silinmemeli.',
'Önce genelleme ve regresyon kapsamı; yeni eğitim bu sonuçla otomatik gerekçelendirilmez. Gerçek bağımsız başarı iddiası için daha sonra tasarımda kullanılmamış, örtüşmesi denetlenmiş aileler gerekir. Kapalı TEST açılmadı. Bu incelemede yeni pilot, model çıkarımı veya eğitim başlatılmadı.']
textfile('SONUC-INCELEMESI.txt',lines)
error_lines=['P135 — P0G0 kalan on hata; bütün beklenen cevaplar ressam.','Yeni çıkarım yok; kaydedilmiş veriler.','']
cards=''
for i,c in enumerate(r['remaining_P0G0_errors'],1):
 opts=' | '.join(chr(65+j)+') '+v for j,v in enumerate(c['choices']))
 margin=c['margins']['P0G0']['gold_minus_absence']
 error_lines += [f'{i}. {c["id"]}',c['sentence'],c['question'],opts,'SF / P0 / G0 / P0G0: '+' / '.join(c['answers'][a] for a in V),c['field_lines']['P0G0'],f'P0G0 ressam−Belirtilmedi marjı: {margin}; doğru olay/rol/alan/D mevcut.','']
 cards+='<details><summary>'+esc(str(i)+'. '+c['id'])+'</summary><p>'+esc(c['sentence'])+'<br>'+esc(c['question'])+'</p><p>'+esc(opts)+'</p><p>'+esc(c['field_lines']['P0G0'])+'</p><p>Beklenen ressam; dört görünümde de Belirtilmedi. P0G0 doğru−yokluk marjı: '+esc(margin)+'. Kaynakta açık sahip yokluğu korunuyor.</p></details>'
textfile('10-KALAN-HATA.txt',error_lines)
main_table=table(['Görünüm','Doğru / ortak kayıt','SF’ye göre düzelen','SF’ye göre bozulan'],[[a,str(r['paired_totals'][a]['correct'])+'/176', '—' if a=='SF' else len(r['transitions'][a+'-SF']['fixed']),'—' if a=='SF' else len(r['transitions'][a+'-SF']['broken'])] for a in V])
category_table=table(['Grup','SF','P0','G0','P0G0'],[[name]+[str(r['paired_categories'][cat][a]['correct'])+'/'+str(r['paired_categories'][cat][a]['n']) for a in V] for cat,name in [('subject_owner_absent','Sahip-yok olayında özne'),('subject_owner_present','Sahip-var olayında özne'),('owner_present','Sahip-var sorusu'),('owner_absent','Sahip-yok sorusu')]])
Btable=table(['Nesne / diziliş','SF','P0','G0','P0G0'],[[obj+' / '+order]+[str(sum(x['totals'][a]['correct'] for x in r['B_cells'] if x['object']==obj and x['order']==order))+'/16' for a in V] for obj in ['resim','tahta'] for order in ['VSO','SVO']])
matrices=''
for o in r['options']:
 cells={(x['actor_position'],x['absence_position']):x for x in o['position_matrix']}
 matrices+='<h3>'+esc(o['object']+' / '+o['order']+': '+str(o['correct'])+'/24')+'</h3><p>Satır ressamın harfi; sütun Belirtilmedi’nin harfi. Her geçerli hücrede iki çeldirici sırası var.</p>'+table(['ressam / Belirtilmedi','A','B','C','D'],[[a]+['—' if a==b else str(cells[a,b]['correct'])+'/2' for b in 'ABCD'] for a in 'ABCD'])
 for flip in o['distractor_flip_cards']:
  a,b=flip['before'],flip['after'];pa=idx[a['id']];pb=idx[b['id']]
  matrices+='<p><strong>Yalnız çeldirici sırası değişiyor:</strong><br>'+esc(a['id']+': '+str(a['choices'])+' → '+a['answers']['SF'])+'<br>'+esc(b['id']+': '+str(b['choices'])+' → '+b['answers']['SF'])+'</p>'
case_table=table(['Değişken','Görünüm','Düzelen / bozulan','Token konumları eşit çift'],[[x['factor'],x['arm'],str(x['fixed'])+' / '+str(x['broken']),str(x['token_layout_equal'])+'/32'] for x in r['factor_slices'] if x['factor']!='order'])
body='<h1>P135 — Sonuç kontrolü</h1><p class="lead">P0G0 ortak 176 kayıtta 166 doğru: SF’ye göre 16 düzelen, 0 bozulan. Sahiplik korumaları sağlam; 10 resim/özne hatası kaldı.</p><p>816 çağrı tamamlandı; teknik kontrol PASS. Yeni çıkarım/eğitim başlatılmadı. Bu görülmüş ailelerden tanıdır; bağımsız başarı oranı değildir.</p>'
body+='<h2>Teknik doğrulama</h2><p>'+esc(lines[4])+'</p><p>'+esc(lines[5])+'</p>'
body+='<h2>Ortak 176 kayıtta gösterim etkisi</h2>'+main_table+'<p>P0: kaynak konumları kapalı. G0: yalnız G0_kök notu kapalı; native G0 analizi değişmez. P0G0: ikisi kapalı. Bütün görünümlerde açık sahip yokluğu korunur.</p>'+category_table
body+='<p>Eski 128 tanıda SF/P0/G0/P0G0: 120/124/121/125. Yeni 48 büyük harf varyantında: 30/34/29/41. P0G0 eski sekiz SF hatasından beşini düzeltti. Karşılaştırma aynı 176 kayıt üzerinde; ek 80 SF permütasyonu ayrı tutuluyor.</p><p>Alan silmek aktif uzunluğu da değiştirir. Kazanç saf metadata anlamına bağlanamaz. P0G0 daha geniş regresyon için adaydır; üretime aktarılmadı.</p>'
body+='<h2>Diziliş ve büyük harf</h2><p>P0G0’daki 32 temiz karşıtta yalnız ham kaynak cümlesinin sırası değişiyor: özneyi başa alma 8 düzelen / 0 bozulan. 23/32 → 31/32. Büyük harfler, cümle dışı metin, aktif uzunluk ve soru/şık/cevap konumları eşit.</p>'+Btable+case_table+'<p>Özne büyük harfinde konumlar eşit değildir; kapitalizasyonun saf etkisi sayılmaz. Fiil büyük harfi eşlerinde konumlar eşittir. İki büyük harfi değiştirmek de genel çözüm sağlamadı.</p>'
body+='<h2>Şık yerleri: 24 düzen, yalnız SF</h2>'+matrices+'<p>Ressam/yokluk yerleri sabitken 48 çeldirici takasından üçü cevabı değiştirdi. P0G0 bütün 24 düzende ölçülmedi; şık sırasına dayanıklılığı henüz kanıtlanmadı. Bu dört doğal diziliş grubunun VSO/SVO karşılaştırması baş harfleri de değiştirir; temiz sıra sonucu yukarıdaki B bloğundadır.</p>'
body+='<h2>Kalan 10 P0G0 hatası</h2><p>Hepsi ressam–resim, sahip-yok özne sorusu. Dokuz VSO, bir SVO; hepsinde doğru C3/özne/VAR kanıtı ve D cevabı mevcut. Dört görünümde de Belirtilmedi. On hatada skor eşitliği yok.</p>'+cards
body+='<h2>Yol haritası ve sınırlar</h2>'+''.join('<p>'+esc(s)+'</p>' for s in lines[lines.index('YOL HARİTASI')+1:])+'<p>Makine kayıtları: inceleme.json, SON-KONTROL.json ve kaynak-makbuzu.json. Tam metin: SONUC-INCELEMESI.txt; hata kartları: 10-KALAN-HATA.txt.</p>'
page='<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P135 Sonuç İncelemesi</title><style>body{margin:0;background:#f3f6f8;color:#183043;font:16px/1.65 system-ui,sans-serif}main{max-width:1100px;margin:24px auto;padding:28px;background:white}h1{line-height:1.3}h2{margin-top:34px;border-bottom:1px solid #ccd7e1;padding-bottom:8px}table{border-collapse:collapse;width:100%;margin:16px 0}th,td{border:1px solid #ccd7e1;padding:8px;text-align:left}th{background:#edf3f7}.lead{padding:16px;background:#e8f3eb;font-weight:600}details{border:1px solid #ccd7e1;margin:10px 0;padding:12px}summary{cursor:pointer;font-weight:600}p{overflow-wrap:anywhere}@media print{body,main{margin:0;padding:0;background:white}tr{break-inside:avoid}}</style></head><body><main>'+body+'</main></body></html>'
(B/'INCELEME.html').write_text(page,encoding='utf-8')
class QA(HTMLParser):
 def __init__(self):super().__init__();self.cards=0;self.tables=0;self.heads=0
 def handle_starttag(self,t,a):
  if t=='details':self.cards+=1
  if t=='table':self.tables+=1
  if t=='h2':self.heads+=1
qa=QA();qa.feed(page);assert (qa.cards,qa.tables,qa.heads)==(10,8,6)
for f in B.iterdir():
 if f.is_file():assert '\ufffd' not in f.read_text(encoding='utf-8-sig'),f.name
receipt=dict(status='REVIEW_COMPLETE_NO_EXECUTION',at=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(B.iterdir()) if f.is_file() and f.name!='inceleme-makbuzu.json'},html_QA=dict(case_cards=qa.cards,tables=qa.tables,sections=qa.heads),new_model_calls=0,new_native_calls=0,optimizer_steps=0)
(B/'inceleme-makbuzu.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='REPORT_WRITTEN',html_cards=qa.cards,html_tables=qa.tables,files=len(receipt['files_sha256']),new_model_calls=0),ensure_ascii=False))
