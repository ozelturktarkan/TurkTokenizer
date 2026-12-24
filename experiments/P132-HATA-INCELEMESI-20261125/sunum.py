import html,json,collections
ARMS=("N","R","T","D")
CAT={"owner_present":"Sahip var","owner_absent":"Sahip yok","subject":"Özne"}
SPLIT={"new_assessment":"Yeni 256","old_regression":"Regresyon 512"}
def esc(x):return html.escape(str(x))
def pct(v):return f"{100*v:.4f}%".replace(".",",")
def table(headers,rs):
 return "<table><thead><tr>"+"".join("<th>"+esc(x)+"</th>" for x in headers)+"</tr></thead><tbody>"+"".join("<tr>"+"".join("<td>"+esc(x)+"</td>" for x in row)+"</tr>" for row in rs)+"</tbody></table>"
def mini(c):
 return [c["id"],c["answer"],*[str(c["predictions"][a])+(" ✓" if c["correct"][a] else " —" if c["predictions"][a] is None else " ✗") for a in ARMS]]
def write_outputs(out,summary,cases,cohort):
 s=summary["stats"]
 intro=[
 "P132 — 33 T HATASININ TEK TEK İNCELEMESİ",
 "25 Kasım 2026. Mevcut çıktıların ajan incelemesi; bağımsız insan gold değildir.",
 "19 yeni + 14 regresyon hatası; 20 aile ve onların 160 soruluk karşıt çevresi.",
 "Yeni model/native çıkarımı veya eğitim yok. P21 ve mühürlü P132 verisi/kodu/çıktıları değişmedi.",
 "",
 "KAVRAM DÜZELTMESİ",
 "Doğru olay/alan, dış soru–olay eşleyicisi ve D alan okuyucusunun hesapladığı değerdir.",
 "T'nin iç temsilde doğru alanı seçtiği gözlenmiş değildir. T'ye rol + C numarası veriliyor;",
 "tam üç olay tablosu korunuyor ve seçilmiş kaynak alanını bağlayıcı kılan bir okuma sınırı yok.",
 "D'nin seçtiği ham alan, T izinde ayrıca 'seçilen kaynak değeri' olarak sunulmuyor.",
 "Bu nedenle hata sınırı: doğru dış kanıttan son SLM seçeneğine geçiş. İç dikkat/ezber mekanizması kanıtlanmadı.",
 "",
 "AYRIŞAN ÖRÜNTÜLER"]
 intro += [f"{name}: {count}" for name,count in s["by_pattern"].items()]
 intro += ["",
 f"Soru rolü, olay, kaynak aralığı ve gerçek giriş/maske/position hash'i 33/33 vakada doğrulandı; A/B/C/D eşleme kayması yok.",
 f"D: {s['D_correct']} doğru, {s['D_abstain']} çekimser. Tek çekimser F007 present B owner: kadı/kadın çokluğu; yanlış öğrenci bu alanın adayı değil.",
 f"N→T yeni kayıp {s['N_to_T_new_loss']}; R→T yeni kayıp {s['R_to_T_new_loss']}. Diğerleri T'de süren ya da yanlış türü değişen kayıtlardır.",
 f"Diğer cümle sırasında T doğru: {s['other_order_T_correct']}/33. Aynı bağlamın öteki rol sorusunda T doğru: {s['other_role_T_correct']}/33.",
 "A/B karşıtı cümle sırası, C kimlikleri ve token konumlarını birlikte değiştirir; tek bir neden izole edilmez.",
 f"Yanlış T cevabının dört seçenek koşullu softmax'ı >=%90: {s['T_top_softmax_ge90']}/33; >=%99: {s['T_top_softmax_ge99']}/33.",
 "Bu olasılıklar kalibre edilmiş doğruluk güveni değildir; burada yeni güven eşiği seçilmedi.",
 "",
 "SAHİP-VAR KAYIPLARI",
 "Yeni bölüm: N 6 hata -> T 7; 1 düzelen (F019 present B owner), 2 bozulan (F010 present A/B owner).",
 "Regresyon: N 1 hata -> T 2; düzelen yok, 1 bozulan (F007 present A owner).",
 "Bu üç yeni sahip-var kaybının tamamında üç kaynak satırının da açık sahibi var; yokluk satırı bulunmuyor.",
 "F010 A: N işçi (%71,57), R Belirtilmedi (%95,83), T Belirtilmedi (%98,74). Rol ekinde başlayan kayıp.",
 "F010 B: N işçi (%99,95). R'de işçi/Belirtilmedi logits'i 23,25/23,25; ilk maksimum C sayesinde doğru.",
 "T'de Belirtilmedi %55,13 ve işçi %42,93. R'yi kararlı doğru sayıp büyük bir olay-eki kaybı gibi yorumlama.",
 "Regresyon F007 A: N memur %99,999; R memur %99,898; T kadın %99,679. B sırasında T memur doğru.",
 "Kadın hem aynı fiilli rakibin sahibi hem farklı fiilli olayın öznesidir; iç kaynak rolü ayrılamıyor.",
 "",
 "YOKLUK KAPSAMI",
 "F010 A/B owner: açık sahip işçinin mevcutken desteksiz yokluk. Başka satırdaki yokluğun kopyası değil.",
 "F016 absent B subject ve F018 absent A subject: özne ressam açıkken sahip-yok durumuyla uyumlu yanlış Belirtilmedi.",
 "İkincisi N/R'de de yanlıştır; yeni kayıp değil, işçi cevabından yanlış Belirtilmedi'ye geçiştir.",
 "",
 "EĞİTİM GİRDİSİNDEKİ YAPI (YENİ EĞİTİM YOK)",
 "Mevcut N'nin P131 görev eğitimindeki 512 N promptunda yeni 'Soru çözümlemesi:' izi 0 kez geçiyor.",
 "256 eğitim bağlamının tamamı üç kişili; aynı fiilli rakibin sahibi ile farklı fiilli olayın öznesi aynı kişi.",
 "Yeni dört kişili örnekler bu iki rolü ayırıyor. 9 hata başka fiilli özneye, 5 hata aynı fiilli rakip sahibe açıkça ayrılabildi.",
 "Eski 12 çift-rol hatasında iki neden ayrıştırılamıyor. Bu yapı öğrenilmiş kestirme olasılığını destekler; ne öğrendiğini kanıtlamaz.",
 "Temel modelin daha önce hangi metinleri gördüğüne ilişkin iddia yok. Yeni iz, görev eğitiminin biçiminden farklıdır.",
 "",
 "SONUÇ",
 "Bulgular olay eşleyicisini genişletmeye veya P21 adaylarını değiştirmeye yöneltmiyor.",
 "Öncelik, istenen alanı kaynak aralığına bağlamak ve yokluğu yalnız doğru rol içinde kullanmak.",
 "P132'nin pozitif toplam T-N farkına rağmen sahip-var koruma koşulu geçmedi; bu karar değişmedi.",
 "Yeni 256 ve bu 33 örnek artık görülmüş geliştirme verisidir; yeni bağımsız doğrulama diye kullanılamaz.",
 ""]
 lines=intro[:]
 owner=[c for c in cases if c["category"]=="owner_present" and c["N_to_T_new_loss"]]
 body=['<h1>P132 · 33 T hatası</h1><p class="lead">Doğru dış kanıt var; son model cevabı bu alana bağlı kalmıyor.</p>',
 "<p>Yeni model/native çağrısı: 0 · Eğitim: 0 · P21 ve P132 korundu. Ajan incelemesi; insan gold değildir.</p>",
 "<h2>Ne doğrulandı, ne bilinmiyor?</h2><p>33 sorunun dış rolü, olayı, kaynak alanı ve gerçek girdisi doğrulandı. T'nin içte hangi alanı seçtiğine ilişkin iz yok. T tam tabloyu ve rol/olay işaretini görüyor; D kaynak alanını doğrudan okuyor. Gözlenen cevap ilişkileri iç nedensel mekanizma kanıtı değildir.</p>",
 table(["Gözlenen örüntü","Vaka"],s["by_pattern"].items()),
 f"<p>Diğer sırada doğru: {s['other_order_T_correct']}/33 · Öteki rol sorusu doğru: {s['other_role_T_correct']}/33 · D doğru: 32/33, 1 çekimser · Yanlış cevap olasılığı ≥%90: 20/33.</p>",
 "<h2>Sahip-var bölümündeki üç yeni N→T kaybı</h2>",
 table(["Vaka","Soru","Açık alan","N","R","T","Diğer sırada T"],[
  [c["id"],c["question"],c["selected_event"]+" "+c["source_field"]["value"],c["predictions"]["N"],c["predictions"]["R"],c["predictions"]["T"],c["other_order"]["predictions"]["T"]] for c in owner]),
 "<p>Bu üç bağlamın tüm satırlarında açık sahip var. F010 B'nin R cevabı eşit logits'te (23,25 / 23,25) ilk maksimum C seçeneğiyle doğru sayılıyor. Yeni bölümde 1 düzeltme ve 2 kayıp; regresyonda 0 düzeltme ve 1 kayıp var.</p>",
 "<h2>Eğitim biçimi ve yorum sınırı</h2><p>P131 görev eğitimindeki 512 N girdisinde yeni rol/olay izi yok. 256 eğitim bağlamının tamamında rakip sahip ve başka fiilli özne aynı kişide birleşiyor. Bu gözlem kestirme öğrenme olasılığıyla uyumlu; iç model nedenini kanıtlamıyor. Sabit fiziksel dolgu farklı metinlerin etkin token/konum etkisini ortadan kaldırmaz.</p>",
 "<h2>Tek tek inceleme</h2>",
 '<div class="filters"><label>Bölüm <select id="split"><option value="">Tümü</option><option value="new_assessment">Yeni</option><option value="old_regression">Regresyon</option></select></label><label>Rol <select id="category"><option value="">Tümü</option><option value="owner_present">Sahip var</option><option value="owner_absent">Sahip yok</option><option value="subject">Özne</option></select></label><label><input id="loss" type="checkbox">Yalnız N→T yeni kayıplar</label><input id="search" placeholder="Soru, kişi, aile veya örüntü"><span id="count"></span></div>']
 for c in cases:
  field=c["source_field"];span=field.get("source")
  source="Belirtilmedi / "+c["selected_event"]+" / EXPLICIT_ABSENCE" if not span else f'{field["value"]} / {span["sentence_id"]}:{span["start"]}-{span["end"]}'
  heading=f'{c["no"]:02}. {c["id"]} — {CAT[c["category"]]}'
  lines.extend(["="*70,heading,c["context"],c["question"],"Seçenekler: "+" | ".join(chr(65+i)+") "+x for i,x in enumerate(c["choices"])),
   "Referans: "+c["answer"],"Dış alan: "+source,"T izi: "+c["trace"],"Örüntü: "+c["pattern_label"]])
  for a in ("N","R","T"):
   z=c["scores"][a]
   lines.append(f'{a}: {c["predictions"][a]}; p(seçilen)={pct(z["top_probability"])}; p(referans)={pct(z["gold_probability"])}; logits={z["logits"]}; eşit üstler={z["top_ties"]}')
  lines.extend(["D: "+str(c["predictions"]["D"])+" / "+c["D_state"],"GÖZLEM: "+c["manual_review"]["observation"],
   "YORUM/SINIR: "+c["manual_review"]["interpretation"],"Diğer sıra: "+json.dumps(c["other_order"],ensure_ascii=False),
   "Sahiplik karşıtı: "+json.dumps(c["owner_counterpart"],ensure_ascii=False),
   "Aynı bağlamın diğer rolü: "+json.dumps(c["other_role"],ensure_ascii=False),""])
  body.append(f'<article class="case" id="case-{c["no"]}" data-split="{c["split"]}" data-category="{c["category"]}" data-loss="{str(c["N_to_T_new_loss"]).lower()}">')
  body.append("<h3>"+esc(heading)+"</h3><p><strong>"+esc(c["question"])+"</strong></p><pre>"+esc(c["context"])+"</pre>")
  body.append("<p>Seçenekler: "+esc(" | ".join(chr(65+i)+") "+x for i,x in enumerate(c["choices"])))+"</p>")
  body.append("<p><strong>Referans:</strong> "+esc(c["answer"])+" · <strong>Dış kaynak alanı:</strong> "+esc(source)+"</p><pre>"+esc(c["trace"])+"</pre>")
  body.append(table(["Koşul","Cevap","Seçilen olasılığı","Referans olasılığı","Logits / üst eşitlik"],[
   [a,c["predictions"][a],pct(c["scores"][a]["top_probability"]),pct(c["scores"][a]["gold_probability"]),
    str(c["scores"][a]["logits"])+" / "+str(c["scores"][a]["top_ties"])] for a in ("N","R","T")]))
  body.append("<p>D: "+esc(c["predictions"]["D"])+" · "+esc(c["D_state"])+"</p><p><strong>Gözlem:</strong> "+esc(c["manual_review"]["observation"])+"</p><p><strong>Yorum ve sınır:</strong> "+esc(c["manual_review"]["interpretation"])+"</p>")
  body.append("<p>Gözlenen örüntü: "+esc(c["pattern_label"])+"</p>")
  body.append(table(["Karşıt soru","Referans","N","R","T","D"],[mini(c[k]) for k in ("other_order","owner_counterpart","other_role")]))
  body.append("<details><summary>T'nin gerçek tam promptu ve kaynak alanı</summary><pre>"+esc(c["prompts"]["T"])+"</pre><pre>"+esc(json.dumps(field,ensure_ascii=False,indent=2))+"</pre></details></article>")
 lines.extend(["", "Bütün 33 vaka, 20 aile ve 160 karşıt soru inceleme.json içindedir.","İlerleme önerileri: YOL-HARITASI.txt. Hiçbiri bu incelemede çalıştırılmadı."])
 (out/"33-HATA.txt").write_text("\n".join(lines)+"\n",encoding="utf8")
 body.append('<h2>Sonraki adım</h2><p>Öncelik: kaynak alanını açık gösterme ile rakip satırları kaldırma etkisini ayrı sınamak. P21/adayı değiştirmek veya hemen eğitim başlatmak önerilmiyor. Ayrıntılı, henüz uygulanmamış öneri YOL-HARITASI.txt dosyasındadır.</p>')
 css="body{font:16px/1.55 system-ui,sans-serif;max-width:1220px;margin:30px auto;padding:0 20px;color:#172831;background:#f5f8fa}h1{font-size:32px}h2{margin-top:32px}.lead{font-size:20px}table{border-collapse:collapse;width:100%;margin:12px 0;background:white}th,td{padding:8px 10px;border:1px solid #cad5dc;text-align:left}th{background:#e3edf3}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2f7;padding:12px}.case{background:white;border:1px solid #c7d3db;padding:18px;margin:20px 0;border-radius:7px}.filters{position:sticky;top:0;background:#dfeaf1;padding:12px;display:flex;flex-wrap:wrap;gap:12px}input,select{font:inherit;padding:6px}.case[hidden]{display:none}summary{cursor:pointer}"
 js="const cards=[...document.querySelectorAll('.case')];const s=document.getElementById('split'),c=document.getElementById('category'),l=document.getElementById('loss'),q=document.getElementById('search');function filter(){let n=0;for(const e of cards){const ok=(!s.value||s.value===e.dataset.split)&&(!c.value||c.value===e.dataset.category)&&(!l.checked||e.dataset.loss==='true')&&(!q.value||e.textContent.toLocaleLowerCase('tr').includes(q.value.toLocaleLowerCase('tr')));e.hidden=!ok;if(ok)n++;}document.getElementById('count').textContent=n+' / 33 vaka';}for(const e of [s,c,l,q])e.addEventListener('input',filter);filter();"
 page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P132 · 33 T hatası</title><style>'+css+'</style><body>'+"".join(body)+"<script>"+js+"</script></body></html>"
 assert page.count('class="case"')==33
 (out/"33-HATA.html").write_text(page,encoding="utf8")
