from pathlib import Path
import json,html
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text(encoding="utf8"))
def esc(x):return html.escape(str(x),quote=True)
def table(head,rr):
 return '<div class="scroll"><table><thead><tr>'+''.join("<th>"+esc(x)+"</th>" for x in head)+"</tr></thead><tbody>"+''.join("<tr>"+''.join("<td>"+esc(x)+"</td>" for x in r)+"</tr>" for r in rr)+"</tbody></table></div>"
def answer(r,a):
 i=r["predictions"][a]
 return "çekimser" if i is None else chr(65+i)+") "+r["choices"][i]+(" ✓" if i==r["target"] else " ✗")
def main():
 d=read("inceleme.json");n=read("yorum-ve-yol-haritasi.json");o=read("ozet.json")
 txt=["P133 — SF'NİN KALAN DÖRT HATASI","25 Kasım 2026. Mevcut çıktılar üzerinden; yeni model/native çıkarımı ve eğitim 0.","",n["conclusion"],""]
 body="<h1>P133 · SF'nin kalan dört hatası</h1><p>25 Kasım 2026 · Mevcut kayıt incelemesi · 4 soru / 2 aile · Yeni çıkarım ve eğitim yok.</p><p class='lead'>"+esc(n["conclusion"])+"</p>"
 brief=[]
 for c in d["cases"]:
  a=c["arms"]["SF"];brief.append([c["id"],c["selected_clause"],c["selected_event_id"],
   f'{100*a["P_absence"]:.6f}%',f'{100*a["P_gold"]:.6f}%',f'{c["arms"]["S"]["absence_minus_gold_logit"]:.4f} → {a["absence_minus_gold_logit"]:.4f}'])
 body+="<h2>Dört vakanın özeti</h2>"+table(["Soru","Seçilen ham olay","C","P(Belirtilmedi | seçenekler)","P(ressam | seçenekler)","Yanlış−doğru logit: S → SF"],brief)
 body+="<p>Her sorunun doğru cevabı ressam; SF cevabı Belirtilmedi. Olasılıklar dört seçenek tokenı arasındadır, kalibre edilmiş güven değildir. A/B karşıtları bağımsız örnekler sayılmaz.</p>"
 txt+=["ÖZET: soru | seçilen olay | C | SF P(Belirtilmedi) | SF P(ressam) | S→SF marjı"]+[" | ".join(x) for x in brief]+[""]
 body+="<h2>Kanıt ve yorum sınırı</h2>"
 for e in n["evidence"]:
  body+="<h3>"+esc(e["level"]+" · "+e["claim"])+"</h3><p>"+esc(e["detail"])+"</p>"
  txt += [e["level"]+" — "+e["claim"],e["detail"],""]
 body+="<h2>Tek tek vaka incelemesi</h2>"
 for index,c in enumerate(d["cases"],1):
  body+="<article id='vaka-"+str(index)+"'><h3>"+esc(str(index)+". "+c["id"])+"</h3>"
  body+="<p>"+esc(n["cases"][c["id"]])+"</p><h4>Tam kaynak bağlam</h4><pre>"+esc(c["context"])+"</pre>"
  body+="<p><strong>"+esc(c["question"])+"</strong></p><p>"+esc(" | ".join(chr(65+i)+") "+x for i,x in enumerate(c["choices"])))+"</p>"
  body+="<pre>"+esc(c["field_line"])+"</pre><p>D: "+esc(c["choices"][c["D"]["prediction"]])+" ✓. Kaynak aralığı: "+esc(c["computed_field"]["source"])+".</p>"
  ar=[]
  for arm,a in c["arms"].items():
   ar.append([arm,chr(65+a["prediction"])+") "+a["answer"],str(a["logits"]),
    f'{100*a["P_gold"]:.6f}%',f'{100*a["P_absence"]:.6f}%',a["absence_minus_gold_logit"],a["active_tokens"]])
  body+=table(["Görünüm","Cevap","A/B/C/D logits","P(doğru)","P(yokluk)","Yokluk−doğru logit","Etkin token"],ar)
  body+="<h4>Aynı ailenin karşıtları</h4>"+table(["Karşıt","Kimlik","Soru","SF cevabı"],[[name,r["id"],r["question"],answer(r,"SF")] for name,r in c["counterparts"].items()])
  body+="<details open><summary>Gerçekte verilen SF girdisi</summary><pre>"+esc(c["prompts"]["SF"])+"</pre></details>"
  for arm in ("N","T","F","S"):
   body+="<details><summary>"+arm+" girdisi</summary><pre>"+esc(c["prompts"][arm])+"</pre></details>"
  body+="<details><summary>Özgün adaylar ve dışlanma nedenleri</summary><pre>"+esc(json.dumps({k:c[k] for k in ("subject_candidates","object_candidates","query_object_candidates")},ensure_ascii=False,indent=2))+"</pre></details></article>"
  txt += [str(index)+". "+c["id"],n["cases"][c["id"]],"TAM BAĞLAM:",c["context"],"SORU: "+c["question"],
   "SEÇENEKLER: "+" | ".join(chr(65+i)+") "+x for i,x in enumerate(c["choices"])),c["field_line"],
   "Görünüm | cevap | logits | P(doğru) | P(yokluk) | marj | token"]+[" | ".join(map(str,x)) for x in ar]+["GERÇEK SF GİRDİSİ:",c["prompts"]["SF"],""]
 labels={"all_subject":"Tüm özne","subject_owner_present":"Sahip var, özne","subject_owner_absent":"Sahip yok, özne",
  "exact_question":"Resmi kim sildi?","exact_question_other_subject":"Aynı soru, yazar cevabı","ressam_subject":"Tüm ressam özne cevapları",
  "ressam_other_question":"Ressam cevabı, diğer sorular","same_families_owner":"İki ailenin sahip soruları",
  "same_families_present_subject":"İki ailenin sahip-var özne karşıtları","ressam_yaziyi":"Yazıyı kim sildi? / ressam"}
 groups=[[labels[k],v["correct"],v["rows"],v["families"]] for k,v in d["cohort_counts"].items()]
 body+="<h2>Doğru karşıt örnekler</h2>"+table(["Grup","SF doğru","Soru","Aile"],groups)
 body+="<p>Gruplar örtüşebilir ve geçmiş sonuçlardan seçilmiştir. Başka kişi/nesne grupları seçenek, bağlam ve kaynak biçimi bakımından da farklıdır; tek değişkenli müdahale sayılmaz.</p>"
 body+="<h3>İki ailenin 16 sorusu</h3>"+table(["Kimlik","Soru","Doğru","N","T","F","S","SF"],[[r["id"],r["question"],r["answer"],*[answer(r,a) for a in ("N","T","F","S","SF")]] for r in d["family_neighborhood"]])
 txt+=["GRUPLAR: ad | SF doğru | soru | aile"]+[" | ".join(map(str,x)) for x in groups]+[""]
 t=d["training"]
 body+="<h2>N görev eğitimi kapsamı</h2><p>512 soru / 256 bağlam. Aynı soru 10 kez, 5 ailede var; cevaplar "+esc(t["exact_question_answers"])+". Ressam cevabı 0. 256 özne sorusunda yanlış yokluk etiketi 0.</p>"
 body+="<p>Ressam özne cevabı 16; sahip-yok ressam cevabı 8. Eğitimdeki bütün olaylarda ressam özne + resim nesne birleşimi 0. Bu eksik birleşim, taban modelin ön eğitiminde yokluk iddiası veya tek başına kanıtlanmış neden değildir.</p>"
 body+=table(["Kimlik","Soru","Eğitim cevabı"],[[r["id"],r["question"],r["answer"]] for r in t["exact_question_examples"]+t["ressam_absent_examples"]])
 body+="<h2>Önceki kapsam yönergesinden gelen sınır</h2><p>Eski N/N çapraz kontrolde 4 düzelme / 21 bozulma: hata 14→31; sahip-yok 2→19; özne 11→11. F029-B düzeldi, F029-A yanlış kaldı. Bunlar SF koşusu değildir; tam bağlam, microbatch=2 ve ayrı dolgu düzenidir.</p><pre>"+esc(d["prior_instruction"]["scoped"])+"</pre>"
 body+="<h2>Netleşen yol haritası — henüz uygulanmadı</h2>"
 for step in n["roadmap"]:
  body+="<h3>"+esc(str(step["step"])+". "+step["title"])+"</h3><p>"+esc(step["detail"])+"</p><p><em>"+esc(step["status"])+"</em></p>"
  txt+=[str(step["step"])+". "+step["title"],step["detail"],step["status"],""]
 body+="<h2>Koruma ve doğrulama</h2><p>"+esc(n["preservation"])+"</p><p>20 N/T/F/S/SF girdi metni/tokenı ve fiziksel token/maske/konum özeti mevcut kayıtla yeniden doğrulandı. 375 sabit kaynak özeti ve 166 P21 dosyası korundu. İnceleme model modüllerini yüklemeyi engeller.</p>"
 txt+=[n["preservation"],"20 kayıtlı görünüm ve şekil özeti doğrulandı; 375 kaynak + 166 P21 dosyası korundu."]
 css="body{font:16px/1.6 system-ui;max-width:1250px;margin:25px auto;padding:0 18px;color:#183642;background:#f8fafb}h1,h2,h3{line-height:1.3}.lead{background:#e7f2f2;padding:18px}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;background:white;margin:14px 0}th,td{padding:9px;border:1px solid #c7d8df;text-align:left}th{background:#e5eef4}article{border:1px solid #bdd1da;padding:20px;margin:25px 0;background:white}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef3f7;padding:14px}summary{cursor:pointer;font-weight:600}"
 page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P133 SF — dört hata incelemesi</title><style>'+css+"</style><body>"+body+"</body></html>"
 assert page.count("<article ")==4
 (P/"4-HATA.html").write_text(page,encoding="utf8")
 (P/"4-HATA.txt").write_text("\n".join(txt)+"\n",encoding="utf8")
 print("4 individual case reports, 16 family counterparts, training coverage and roadmap rendered.")
if __name__=="__main__":main()
