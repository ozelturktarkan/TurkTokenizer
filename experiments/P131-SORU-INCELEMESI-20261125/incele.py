"""P131 kayıtlarından salt okunur soru incelemesi; model/egitim/native sureci calistirmaz."""
from pathlib import Path
import json, hashlib, sqlite3, sys, collections, math, argparse, html
from datetime import datetime, timezone
B=Path("V:/TurkTokenizer/Deneyler/P131-20261125")
ROOT=Path("C:/TurkTokenizer")
ARMS="PENX"
def read(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def norm(s): return s.replace("I","ı").replace("İ","i").lower()
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
def verify(p,h): assert sha(p)==h,str(p)
# Yalnız saf kanıt/serileştirme modülü; dataset, worker ve model içe aktarılmaz.
sys.dont_write_bytecode=True
sys.path.insert(0,str(B/"scripts"))
from evidence import build_evidence,render,INSTRUCTION
from tokenizers import Tokenizer

NOTES=[
("F012:present:B:subject","Olay tablosuyla düzelen özne",
 "Doğru cevap C2'deki çocuk. P'nin doktor cevabı C1'in öznesi ve C3'ün sahibidir. E ve N çocuğu seçiyor. A sırasında bütün kollar doğru; P'nin B sırası kaybını E/N bu ailede gidermiş. E=N girdisi olduğundan bu düzeliş açık yokluk ifadesine özgü değildir."),
("F012:absent:B:subject","Sahip çıkarılsa da korunan özne düzeltmesi",
 "C2'de mektubu okuyan çocuk; sahip silinmesi özneyi değiştirmiyor. P yine doktor diyor, E/N çocuk diyor. N'nin sahip yokluğunu her özne sorusunda Belirtilmedi'ye çevirmediğini gösteren karşı örnek."),
("F016:present:A:owner","Açık sahibin atlanması düzeldi",
 "C2'de Hemşirenin çizgisini ifadesi açık sahibin hemşire olduğunu gösteriyor. P Belirtilmedi demiş; E/N doğru. B sırasında P de doğru. Bu, açık sahibin sıra duyarlı atlanmasıdır; N'ye özgü yokluk etkisi değildir."),
("F020:present:A:owner","Açık sahibin atlanması düzeldi",
 "C3'te Komşunun kitabını ifadesi sahibin komşu olduğunu gösteriyor. P Belirtilmedi, E/N komşu diyor. B sırasında P doğru. E=N girdisinde olay tablosuyla birlikte görülen düzeliş; tek başına doğru tablonun nedensel katkısını ispatlamaz."),
("F020:absent:A:owner","Özneye sahiplik yükleme düzeldi",
 "C3'te Kitabı öğretmen okudu: öğretmen özne, açık sahip yok. P öğretmen diyerek özne cevabını sahiplik sorusuna taşımış. E ve N Belirtilmedi diyor; yalnız N'ye özgü kazanç değil."),
("F024:present:B:subject","Başka olay ve rolün kişisi; aynı E/N girdisi",
 "C2'de alan ressam. N şair diyor: şair C1'de farklı fiilin öznesi, C3'te aynı fiilli diğer olayın sahibidir. Hedefin sahibi şoför olduğundan basit hedef-sahip/özne karışması değil. E doğru, E=N girdi metni aynı. A sırası N'de doğru. Yokluk ifadesi bu promptta hiç yok; model eğitimi farkı ve sıra duyarlılığı incelenmeli."),
("F024:absent:A:subject","Sahip yokluğunun özne cevabına taşınmasıyla uyumlu",
 "C1'de Aldı bardağı ressam ve tabloda özne=ressam açık. Buna rağmen N Belirtilmedi diyor (%99,62 dört-seçenek olasılığı); P/E ressam diyor. Ortak yönerge sahip yokluğunu soru rolüne bağlamadan Belirtilmedi seç diyor. Bu kapsam kusuru güçlü bir aday açıklama; kesin nedensellik henüz gösterilmedi. B sırasında N şair diyor: sıra değişimi hatayı düzeltmiyor, yanlış cevabı değiştiriyor."),
("F024:absent:B:subject","Aynı ailede sıra ile değişen yanlış cevap",
 "C2 öznesi ressam doğru sunulmuş; N şair diyor. Şair C1 öznesi/C3 sahibi. E de yanlış ama Belirtilmedi diyor. A sırasında N Belirtilmedi, B sırasında şair: salt genel yokluk etkisi yerine olay/rol ve sıra etkileşimi var. N, yokluk alanını hem yanlış role taşıyabiliyor hem başka kişiyle karıştırabiliyor."),
("F025:present:A:subject","Başka olay ve rolün kişisi; aynı E/N girdisi",
 "C2'de kutuyu açan yazar. N işçi diyor: C1'de okuma olayının öznesi, C3'te diğer açma olayının sahibi. E doğru ve girdisi N ile aynı. B sırasında ve iki sahip-çıkarılmış karşıtta N doğru. Bu örnekte yokluk metni bulunmadığından anlık yokluk ifadesi neden olamaz."),
("F029:present:B:subject","Aile boyunca aynı yanlış kişide kalma",
 "C1'in öznesi ressam; N memur diyor. Memur C2'de diğer silme olayının sahibi, C3'te açma olayının öznesi. E aynı girdide doğru. N bu ailenin dört özne varyantında da memur diyor; P/E A sırasında memur, B sırasında ressam diyor. Bu iki yeni bozulma, ailede zaten bulunan diğer iki özne hatasını genişletiyor."),
("F029:absent:A:owner","Açık yoklukla kişi uydurmanın düzelmesi",
 "C3'te Ressam sildi resmi: açık sahip yok. P/E memur diyor; N Belirtilmedi diyor. Memur başka silme olayının sahibi ve açma olayının öznesi. Bu 20 soru içinde N'nin doğru, E'nin yanlış olduğu tek düzeliş; aynı ailenin özne soruları N'de hâlâ yanlış."),
("F029:absent:B:subject","Yokluk eklenince de aynı yanlış kişide kalma",
 "C1 öznesi ressam; N memur diyor. Memur C2 sahibi/C3 öznesi. P/E doğru. Sahibi olan ve olmayan B varyantlarında aynı hata var; yalnız açık yokluk ifadesi açıklaması yetersiz. A sırasında da N memur demeye devam ediyor."),
("F030:present:B:subject","Olay tablosuyla düzelen özne",
 "C2'de şişeyi alan şoför. P öğretmen demiş; öğretmen C1'in farklı fiilli öznesi ve C3'ün aynı fiilli sahibidir. E/N doğru. A sırasında bütün kollar doğru. E=N girdisi; yokluk ifadesine özgü bir düzeliş değil."),
("F033:present:A:subject","Başka olay ve rolün kişisi; aynı E/N girdisi",
 "C1'de resmi silen kadın. N ressam diyor: C2'de açma olayının öznesi, C3'te diğer silme olayının sahibi. E doğru, E=N girdisi aynı. B sırasında ve iki sahip-çıkarılmış özne karşıtında N doğru. Basit devrik cümle açıklaması da tek başına yetmiyor."),
("F033:absent:A:owner","Yokluk bilgisine rağmen başka sahibin taşınması",
 "C1'de resmi silen kadın, açık sahip belirtilmemiş. N/E ressam diyor; ressam C3'te çizginin sahibi ve C2'de pencereyi açan kişi. P doğru. B sırasında N/E Belirtilmedi'ye dönüyor. Yokluk bilgisini yazmak yetmemiş; hangi olayın sahibi sorulduğu korunmamış."),
("F033:absent:B:owner","Sıra değişince aynı sahiplik sorusunun düzelmesi",
 "C2'de resmin açık sahibi yok. P ressam diyor; N/E Belirtilmedi diyor. A sırasında P doğru, N yanlışken B sırasında tersi oluyor. B'deki tek düzelişi ailede tam sahiplik çözümü diye saymamak gerekir."),
("F040:absent:A:subject","Aynı fiilli başka olayın öznesi",
 "C2'de çantayı alan yazar. N öğrenci diyor; öğrenci C3'te bardağı alan kişidir. Fiil aynı, nesne farklı: fiil eşleşmesi tek başına hedef olayı ayıramaz. E doğru; N diğer üç özne varyantında doğru. Bu kayıtta yanlış kişinin hangi rakip özne olduğu açık, modelin gerçekten o satıra baktığı yine kanıtlanmış değil."),
("F041:absent:A:subject","E ile ortak olay/rol karışması",
 "C3'te tahtayı silen yazar. N/E öğretmen diyor: öğretmen C1'in okuma öznesi, C2'nin çizgi sahibidir. P doğru. Sahipli A varyantında P de aynı öğretmen hatasını yapıyor; B sırasında tüm kollar doğru. N'ye özgü bir yokluk mekanizması değil, A sırası ve rol eşlemesi sorunu."),
("F044:present:A:subject","Açık özneye rağmen Belirtilmedi cevabı düzeldi",
 "C3'te dolabı açan öğretmen; P Belirtilmedi demiş, E/N doğru. Bağlamda bütün sahipler de açık. Bu örnek, Belirtilmedi hatalarının her zaman gerçek sahip yokluğundan kaynaklanmadığını gösterir. Diğer üç varyantta P de doğru."),
("F055:present:A:owner","Açık sahibin atlanması düzeldi",
 "C2'de komşunun romanını ifadesinin sahibi komşu. P Belirtilmedi, E/N komşu diyor. B sırasında P de doğru. Açık sahibi olayla ilişkilendirme/sıra sorunu; E=N girdisi olduğundan N'nin yokluk ifadesine özgü bir kazanım değil.")
]
ROADMAP="""P131 — BULGULARA DAYALI YOL HARİTASI
Bu bir öneri kaydıdır; yeni eğitim, model çıkarımı veya yeni deney paketi çalıştırılmadı.

1. Önce mevcut teşhisi sabitle
20 değişen soru, 12 ailenin 96 sorusu ve bütün 256 özne sorusunun betimsel paydaları
bu incelemede saklandı. P131 görülmüş geliştirme/regresyon verisidir. Eski ölçütleri,
sonuçları, model checkpoint'lerini ve makbuzlarını değiştirme.
P21/A1/ID/BPE ve A2/A3 bu sorunun düzeltme alanı değildir. Bu pilot P128/P119
kanıtını kullanan tüketici sunumunu/eğitimini sınar.

2. En küçük sonraki çalışma: eğitim gerektirmeyen, sabit checkpoint kontrolü
Önce E ve N checkpoint'lerinin her birine hem E hem N metnini vererek 2×2
model–girdi karşılaştırmasını P131'in tüm 512 sorusunda yapmak önerilir.
Aynı model + farklı metin anlık yokluk ifadesini; aynı metin + farklı model
eğitim sonucunu ayırır. Sahipli 256 soruda E/N metin ve token dizileri aynı
olduğundan aynı checkpoint'in bu iki hücresi aynı sonucu vermeli.
Ardından ayrı bir faktör olarak yalnız yönergeyi daralt:
'Sorunun istediği rolü cevapla. Özne sorusunda eylemi yapan kişiyi belirt.
Yalnız sahiplik sorusunda, sorulan olayın açık sahibi belirtilmemişse
Belirtilmedi seç. Bir olayın sahip bilgisi diğer olayın öznesini belirlemez.'
Önerilen sözler henüz uygulanmadı/ölçülmedi; prompt değişikliği dağılım etkisi
yaratabilir. Başarıyı yalnız seçilmiş 20 hatada ölçme; 512 sorunun tamamında
düzelen/bozulan çiftleri ve sahip/özne alt kümelerini birlikte raporla.
Mevcut çıktı olasılıkları dört seçenek içinde koşulludur; güvenilirlik kalibrasyonu
veya 'yüksek güvenliyse kabul' kuralı diye kullanma.

3. Soru → olay → rol ayrımını görünür yap
Mevcut kanıt alanları korunarak tüketici katmanında sorulan rol ve olay eşleşmesi
ayrı ara kayıtlar olmalı. Özne sorusunda eylem+nesne (+soruda varsa tamlayan),
sahiplik sorusunda eylem+nesne+soruda verilen özne birlikte eşleşmeli.
Yalnız fiili ya da yalnız kişi adını seçmek yetmez.
Ara kayıt: question_role, event_candidates, selected_event veya AMBIGUOUS/UNKNOWN,
requested_field, alanın kendi durumu ve kaynak aralığı. Doğru hedef satırı,
target_event_reference_only, üretici etiketleri veya cevap seçenekleri eşleyicinin
girdisi olamaz. Bunlar yalnız değerlendirme içindir.
Mevcut native yapı/ID'yi değiştirmeden birden çok mevcut adayı koru; tek eşleşme
yoksa keyfi seçim yapma. ANALIZ_BELIRSIZ ile ACIK_SAHIP_BELIRTILMEMIS ayrı kalmalı.
Soruya göre tablo sunumu yeni, açıkça sürümlenmiş bir tüketici sözleşmesi olur;
P131'in sorudan bağımsız kanıt üreticisine sessiz değişiklik yapılmaz.

4. Teşhisi ayırabilecek yeni geliştirme verisi tasarla
Mevcut üç kişilik döngüde aynı kişi hem diğer aynı-fiilli olayın sahibi hem
üçüncü olayın öznesi. Bu yüzden 7 hatada salt cevaptan hangi rolün karıştığı
belirlenemiyor. Yeni ailelerde bu iki dikkat dağıtıcıyı farklı kişiler yap.
Dört seçenek sabitse hem bu iki ayrı yanlış kişi hem doğru kişi hem Belirtilmedi
yer alabilmeli; rol ve seçenek konumları bağımsız dengelenmeli.
Sahip var/yok × soru rolü × cümle sırası × altı sözcük sırası kontrollü eşlenmeli.
Aynı fiil/farklı nesne; aynı nesne/farklı fiil; soruda belirtilen özne/tamlayanla
ayrılan olaylar eklenmeli. Çözümsüz/çoklu eşleşme, analizi belirsiz ve açık sahibi
belirtilmemiş durumları ayrı referans taşımalı. Zorluğu yalnız yeni veriyle ele al;
P131'de kolay soruları sonradan çıkarma.
Yalnız modelin yanlış yaptığı örneklerden veri seçme; dengeli doğru kontroller,
aile düzeyinde ayrım, tam bağlam/olay ve tek cümle örtüşme kayıtları korunsun.
Yeni görülmemiş değerlendirmeyi tasarım ve eşik seçiminde kullanma; mevcut kapalı
TEST açılmaz. Ajan sentetik referansları insan gold diye adlandırılmaz.

5. Ancak bu ayrımlar netleşince küçük eğitim önerisini sabitle
Eğitimli bir sonraki pilot gerekiyorsa önce kendi protokolü yazılmalı.
Aynı başlangıç/bütçe ve önceden belirlenen seed'lerle rol kapsamı düzeltmesi ile
olay eşlemesi ayrı faktörler olarak karşılaştırılmalı; ikisi tek değişiklik gibi
paketlenmemeli. Olay seçimi doğruluğu, doğru olayda rol seçimi, uçtan uca doğruluk,
sahip-yok yanlış kişiye atama ve özneye yanlış Belirtilmedi verme ayrı ölçülsün.
Sahiplikte düzelme uğruna özne kaybını makro ortalamada saklama. Yanlış ret ve yanlış
kabul/kapsama birlikte raporlanmalı. Basit ve zor alt kümeler ayrı gösterilsin.
P131'in eski +5 puan eşiği değiştirilmez; gelecekteki eşik/örnek sayısı geliştirme
verisindeki tavan ve aile düzeyindeki belirsizlikle önceden belirlenmeli.
Tek seed sonucu mekanizma kanıtı veya genel Türkçe başarısı sayılmamalı.
"""
def main(output=None):
    frozen={str(p):sha(p) for p in B.rglob("*") if p.is_file()}
    receipt=read(B/"release-receipt.json")
    assert receipt["status"]=="COMPLETE"
    for rel,h in receipt["files_sha256"].items(): verify(B/rel,h)
    for rel,h in receipt["identity"]["sources"].items(): verify(B/rel,h)
    verify(B/"data/manifest.json",receipt["identity"]["data_manifest"])
    manifest=read(B/"data/manifest.json")
    for rel,h in manifest["files_sha256"].items(): verify(B/"data"/rel,h)
    lock=read(ROOT/"releases/p21-stable/lock.json")
    verify(ROOT/"releases/p21-stable/lock.json",read(B/"protocol.json")["frozen"]["p21_lock_sha256"])
    for rel,h in lock["files_sha256"].items(): verify(ROOT/rel,h)
    R={r["id"]:r for r in map(json.loads,(B/"data/assessment.jsonl").read_text(encoding="utf8").splitlines())}
    C={c["id"]:c for c in read(B/"data/contexts.json")}
    F={f["id"]:f for f in read(B/"data/families.json")}
    runs={a:{p["id"]:p for p in read(B/f"results/eval-{a}.json")["predictions"]} for a in ARMS}
    for a in ARMS:
        assert set(runs[a])==set(R)
        for i,p in runs[a].items():
            assert p["target"]==R[i]["target"]
            assert p["prediction"]==max(range(4),key=p["probabilities"].__getitem__)
            assert p["correct"]==(p["prediction"]==p["target"])
    flips=[r for i,r in R.items() if runs["P"][i]["correct"]!=runs["N"][i]["correct"]]
    assert [r["id"] for r in flips]==["assessment:"+n[0] for n in NOTES]
    selected_families={r["family_id"] for r in flips}
    family_rows=[r for r in R.values() if r["family_id"] in selected_families]
    contexts={r["context_id"] for r in family_rows}
    tok=Tokenizer.from_file(str(B.parent/"hf-runtime-v1/Qwen3-0.6B-Base/tokenizer.json"))
    cache=sqlite3.connect((B/"data/native-cache.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
    count=collections.Counter()
    for cid in sorted(contexts):
        c=C[cid];events=c["events"];sentences=[e["text"] for e in events]
        bindings=[]
        for e in events:
            found=cache.execute("SELECT binding FROM cache WHERE text=?",(e["text"],)).fetchone()
            assert found,e["text"]
            b=json.loads(found[0]);bindings.append(b)
            assert b["status"]=="G0_CONSENSUS"
            assert b["enumeration_complete"] and b["candidate_generation_complete"]
            ans=b["conditional_role_answer"]
            for key,expected in (("subject",e["subject"]),("object",e["object"]),("predicate",e["verb"]),("possessor",e["owner"])):
                got=e["word_identity"][ans[key]] if ans[key] is not None else None
                assert got==expected,(cid,key)
            count["native_sentence_occurrences"]+=1
        evidence=build_evidence(sentences,bindings)
        assert evidence==c["evidence"]
        for j,ev in enumerate(evidence):
            for role in ("subject","object","predicate","owner"):
                atom=ev[role]
                if atom is None:
                    assert role=="owner" and ev["status"]=="NO_OVERT_OWNER";continue
                at=atom["source"]
                assert at["sentence_id"]=="C"+str(j+1)
                assert sentences[j][at["start"]:at["end"]]==atom["raw"]
                count["source_spans"]+=1
    cache.close()
    for r in family_rows:
        c=C[r["context_id"]];t=c["events"][c["target_event"]]
        assert r["evidence"]==c["evidence"]
        assert r["answer"]==(t[r["role"]] or "Belirtilmedi")
        assert r["choices"][r["target"]]==r["answer"]
        # Reference-only target field is not passed to render.
        for a in ARMS:
            prompt=render(r["context"],r["evidence"],r["question"],r["choices"],a)
            assert prompt==r["prompts"][a]
            assert tok.encode(prompt,add_special_tokens=False).ids==r["ids"][a]
            assert len(r["ids"][a])<=512
            count["prompt_token_roundtrips"]+=1
        if r["role"]=="subject":
            phrase=r["question"].split(" kim ")[0]
            hits=[]
            for j,ev in enumerate(r["evidence"]):
                obj=" ".join([ev["owner"]["raw"]] if ev["owner"] else []) 
                obj=(obj+" "+ev["object"]["raw"]).strip()
                question_end=r["question"].split(" kim ")[1].rstrip("?")
                if norm(obj)==norm(phrase) and norm(ev["predicate"]["raw"])==norm(question_end):hits.append(j)
            assert hits==[c["target_event"]],(r["id"],hits)
            count["subject_question_unique_surface_match"]+=1
    def pred(r,a):
        p=runs[a][r["id"]]
        return dict(answer=r["choices"][p["prediction"]],letter=chr(65+p["prediction"]),
            correct=p["correct"],choice_probability=p["probabilities"][p["prediction"]],
            gold_probability=p["probabilities"][r["target"]],probabilities=p["probabilities"],
            nll=p["nll"],tokens=len(r["ids"][a]))
    def matches(c,value):
        t=c["events"][c["target_event"]]
        return [dict(sentence="C"+str(j+1),role=role,same_verb=e["verb"]==t["verb"],is_target=j==c["target_event"])
            for j,e in enumerate(c["events"]) for role in ("subject","owner") if e[role]==value]
    cases=[]
    for no,(r,note) in enumerate(zip(flips,NOTES),1):
        c=C[r["context_id"]];tp=c["target_event"];t=c["events"][tp]
        variants=[dict(id=v["id"],owner_present=v["owner_present"],order=v["order"],gold=v["answer"],
            target_sentence="C"+str(C[v["context_id"]]["target_event"]+1),predictions={a:pred(v,a) for a in ARMS})
            for v in family_rows if v["family_id"]==r["family_id"] and v["role"]==r["role"]]
        other=next(v for v in variants if v["owner_present"]==r["owner_present"] and v["order"]!=r["order"])
        cases.append(dict(no=no,id=r["id"],family_id=r["family_id"],category=r["category"],
            direction="fixed" if runs["N"][r["id"]]["correct"] else "broken",
            context=r["context"],question=r["question"],gold=r["answer"],choices=r["choices"],
            target_sentence="C"+str(tp+1),target_event=t,
            events=[dict(sentence="C"+str(j+1),**e) for j,e in enumerate(c["events"])],
            evidence=r["evidence"],prompts=r["prompts"],predictions={a:pred(r,a) for a in ARMS},
            wrong_answer_matches={a:matches(c,pred(r,a)["answer"]) for a in ARMS if not pred(r,a)["correct"]},
            E_N_same_prompt=r["prompts"]["E"]==r["prompts"]["N"],
            other_order_N_correct=other["predictions"]["N"]["correct"],
            word_order="".join(F[r["family_id"]]["word_orders"][0]),variants=variants,
            finding=note[1],interpretation=note[2],evidence_verified=True))
    nine=[c for c in cases if c["category"]=="subject" and c["direction"]=="broken"]
    mapping=collections.Counter()
    for c in nine:
        m=c["wrong_answer_matches"]["N"]
        if c["predictions"]["N"]["answer"]=="Belirtilmedi":k="absence_answer_for_known_subject"
        elif any(x["role"]=="subject" and not x["same_verb"] for x in m) and any(x["role"]=="owner" and x["same_verb"] for x in m):k="other_owner_AND_other_verb_subject"
        elif any(x["role"]=="subject" and x["same_verb"] and not x["is_target"] for x in m):k="other_same_verb_subject"
        else:k="other"
        c["observable_error_pattern"]=k;mapping[k]+=1
    counts=dict(questions=len(cases),fixed=sum(c["direction"]=="fixed" for c in cases),
        broken=sum(c["direction"]=="broken" for c in cases),families=len(selected_families),
        family_questions=len(family_rows),contexts=len(contexts),nine_subject_regressions=len(nine),
        regression_families=len({c["family_id"] for c in nine}),nine_patterns=dict(mapping),
        nine_same_E_N_input=sum(c["E_N_same_prompt"] for c in nine),
        nine_E_correct=sum(c["predictions"]["E"]["correct"] for c in nine),
        nine_other_order_N_correct=sum(c["other_order_N_correct"] for c in nine),
        nine_high_choice_probability_ge_90=sum(c["predictions"]["N"]["choice_probability"]>=.9 for c in nine),
        fixes_also_correct_in_E=sum(c["predictions"]["E"]["correct"] for c in cases if c["direction"]=="fixed"),
        p21_files=len(lock["files_sha256"]),checks=dict(count))
    assert counts["questions"]==20 and counts["fixed"]==counts["broken"]==10
    assert counts["nine_subject_regressions"]==9 and counts["nine_same_E_N_input"]==4
    assert dict(mapping)==dict(other_owner_AND_other_verb_subject=7,absence_answer_for_known_subject=1,other_same_verb_subject=1)
    strat=collections.defaultdict(lambda:dict(n=0,P_errors=0,E_errors=0,N_errors=0,X_errors=0))
    for r in R.values():
        if r["role"]!="subject":continue
        c=C[r["context_id"]]
        for group in ("word_order:"+"".join(F[r["family_id"]]["word_orders"][0]),"target_sentence:C"+str(c["target_event"]+1)):
            strat[group]["n"]+=1
            for a in ARMS:strat[group][a+"_errors"]+=not runs[a][r["id"]]["correct"]
    for rel,h in lock["files_sha256"].items():verify(ROOT/rel,h)
    after={str(p):sha(p) for p in B.rglob("*") if p.is_file()}
    assert frozen==after,"Source experiment changed during audit"
    result=dict(status="PASS",at=datetime.now(timezone.utc).isoformat(),counts=counts,cases=cases,
        subject_strata_descriptive=dict(strat),instruction=INSTRUCTION,
        limitations=["Ajan incelemesi; bağımsız insan gold değil.","Seçilmiş hata analizi; model içi nedensellik kanıtı değil.",
            "E ve N ayrı eğitilmiş checkpoint; girdi ve öğrenilmiş ağırlık etkileri karışık.",
            "Üç kişilik rol döngüsü başka olayın sahibi ile farklı fiilin öznesini aynı kişiye bağlıyor.",
            "Tek model seed; aile kümelenmesi var. 9 soru 6 aile, 9 bağımsız olay değil.",
            "Yeni eğitim, model forward, native süreç veya kapalı TEST erişimi yok."],
        roadmap=ROADMAP,source_files_sha256=frozen,p21_files_sha256=lock["files_sha256"])
    if output:
        out=Path(output);out.mkdir(exist_ok=False)
        dump(out/"soru-incelemesi.json",result)
        (out/"YOL-HARITASI.txt").write_text(ROADMAP,encoding="utf8")
        summary=summary_text(result)
        (out/"INCELEME.txt").write_text(summary,encoding="utf8")
        (out/"20-SORU.html").write_text(render_html(result,summary),encoding="utf8")
        (out/"incele.py").write_text(Path(__file__).read_text(encoding="utf8"),encoding="utf8")
        dump(out/"inceleme-makbuzu.json",dict(at=result["at"],files_sha256={p.name:sha(p) for p in out.iterdir() if p.is_file()},
            source_release_receipt_sha256=sha(B/"release-receipt.json"),p21_lock_sha256=sha(ROOT/"releases/p21-stable/lock.json")))
    print(json.dumps(dict(status=result["status"],counts=counts,subject_strata_descriptive=dict(strat),output=str(output)),ensure_ascii=False,indent=2))
def summary_text(result):
    c=result["counts"]
    lines=["P131 — 20 DEĞİŞEN SORUNUN TEK TEK İNCELEMESİ","25 Kasım 2026","",
        "Sonuç: Doğru kanıt tüketiciye ulaşıyor; olay/rol seçimi ve yokluk kuralının kapsamı sorunlu.",
        "Modelin iç nedenini kesin belirlemedik; aşağıdaki rol eşleşmeleri gözlenmiş cevap örüntüleridir.",
        f"20 soru = 10 düzelen + 10 bozulan; 12 aile. 9 bozulan özne sorusu 6 aileye ait.",
        "9 özne hatası: 7 başka olayın sahibi/farklı fiilin öznesi olan kişi; 1 aynı fiilli diğer olayın öznesi; 1 Belirtilmedi.",
        "9 sorunun tümünde doğru özne kaynakta, native önbellekte ve N tablosunda var.",
        "4 soruda E=N girdi metni ve token dizisi: bu hataları prompttaki yokluk ifadesine yüklemek mümkün değil.",
        "E, 9 özne sorusunun 7'sinde doğru. 5/9 sorunun diğer cümle sırası N'de doğru; 4/9'unda hata sürüyor.",
        "10 düzelişin 9'unda E de doğru; yalnız F029:absent:A:owner düzelişi N'de doğru/E'de yanlış.",
        "Eğitimde öğrenilen fark ile anlık ifade etkisi ancak sabit-checkpoint çapraz kontrolle ayrılabilir.",
        "Üç kişilik döngü 7 yanlış kişiye iki farklı rol veriyor; 'yanlış satır' ve 'yanlış rol' kesin ayrılamıyor.",
        "Yönerge sahip yokluğunu yalnız sahiplik sorularıyla sınırlandırmıyor. F024:absent:A:subject bununla uyumlu.",
        "N özne hataları üç cümle konumunda 4'er: salt ilk/son satır veya devriklik açıklaması yeterli değil.",
        "",f"Kontroller: {c['contexts']} bağlam / {c['family_questions']} aile sorusu; "+
        f"{c['checks']['native_sentence_occurrences']} native cümle görünümü; {c['checks']['source_spans']} kaynak aralığı; "+
        f"{c['checks']['prompt_token_roundtrips']} prompt/token eşleşmesi; "+
        f"{c['checks']['subject_question_unique_surface_match']} özne sorusunda tekil nesne+fiil eşleşmesi.",
        f"P21'in {c['p21_files']} kilitli dosyası ve tüm P131 dosyaları değişmemiş. Eğitim/çıkarım çalıştırılmadı.",
        "", "TEK TEK BULGULAR"]
    for x in result["cases"]:
        status="DÜZELDİ" if x["direction"]=="fixed" else "BOZULDU"
        lines+=["",f"{x['no']:02d}. {x['id']} — {status}",x["context"],"Soru: "+x["question"],
            "Referans: "+x["gold"]+"; hedef "+x["target_sentence"],
            " | ".join(a+": "+x["predictions"][a]["answer"] for a in ARMS),x["interpretation"]]
    lines+=["","ÖNERİLEN İLK ADIM","Yeni eğitimden önce mevcut E/N checkpoint'leri üzerinde metin ve yönerge etkisini ayrı kontrol et.",
        "Ardından soru→olay→rol ayrımı ve rol döngüsü kırılmış yeni değerlendirme tasarla.",
        "Ayrıntılı aşamalar YOL-HARITASI.txt içinde; hiçbiri bu incelemede çalıştırılmadı."]
    return "\n".join(lines)+"\n"
def render_html(result,summary):
    esc=html.escape
    intro="\n".join(summary.split("TEK TEK BULGULAR")[0].splitlines()[3:])
    nav=[];cards=[]
    for c in result["cases"]:
        no=c["no"];state="Düzeldi" if c["direction"]=="fixed" else "Bozuldu"
        nav.append(f'<tr><td><a href="#q{no}">{no:02d}</a></td><td>{esc(c["id"].replace("assessment:",""))}</td><td>{esc(c["question"])}</td><td>{esc(c["gold"])}</td><td>{esc(c["predictions"]["P"]["answer"])}</td><td>{esc(c["predictions"]["N"]["answer"])}</td><td>{state}</td></tr>')
        events=[]
        for ev in c["evidence"]:
            sid=ev["sentence_id"];target=" ★" if sid==c["target_sentence"] else ""
            values=[]
            for k in ("predicate","subject","object","owner"):
                v=ev[k]
                values.append(esc(v["raw"])+f'<small>{esc(v["source"]["sentence_id"])}:{v["source"]["start"]}–{v["source"]["end"]}</small>' if v else "Açık sahip belirtilmemiş")
            events.append("<tr><th>"+sid+target+"</th>"+"".join("<td>"+v+"</td>" for v in values)+"</tr>")
        predictions=[]
        for a,p in c["predictions"].items():
            predictions.append(f'<tr><th>{a}</th><td>{esc(p["answer"])}</td><td>{"Doğru" if p["correct"] else "Yanlış"}</td><td>%{p["choice_probability"]*100:.2f}</td><td>%{p["gold_probability"]*100:.2f}</td></tr>')
        variants=[]
        for v in c["variants"]:
            label=v["id"].split(":",2)[2]
            variants.append("<tr><td>"+esc(label)+"</td><td>"+esc(v["gold"])+"</td>"+"".join("<td>"+esc(v["predictions"][a]["answer"])+"</td>" for a in ARMS)+"</tr>")
        prompts="".join(f'<details><summary>{a} — kayıttaki tam girdi</summary><pre>{esc(p)}</pre></details>' for a,p in c["prompts"].items())
        cards.append(f'''<article id="q{no}" class="{c['direction']}"><h2>{no:02d}. {esc(c['id'])} <span>{state}</span></h2>
<p class="question">{esc(c['question'])}</p><p><b>Referans:</b> {esc(c['gold'])} · <b>Hedef:</b> {c['target_sentence']} · E/N girdisi aynı: {"Evet" if c['E_N_same_prompt'] else "Hayır"}</p>
<pre>{esc(c['context'])}</pre><table><tr><th>Olay</th><th>Eylem</th><th>Özne</th><th>Nesne</th><th>Açık sahip</th></tr>{''.join(events)}</table>
<p>★ Hedef yalnız incelemede işaretlendi; model girdisine bu işaret veya referans hedef eklenmedi.</p>
<table><tr><th>Kol</th><th>Cevap</th><th>Durum</th><th>Seçilen cevabın olasılığı</th><th>Doğru cevabın olasılığı</th></tr>{''.join(predictions)}</table>
<p><b>{esc(c['finding'])}.</b> {esc(c['interpretation'])}</p>
<details open><summary>Aynı ailenin sahiplik ve sıra karşıtları — aynı soru rolü</summary><table><tr><th>Varyant</th><th>Referans</th><th>P</th><th>E</th><th>N</th><th>X</th></tr>{''.join(variants)}</table></details>
{prompts}<p><a href="#top">Listeye dön</a></p></article>''')
    strata="".join("<tr><td>"+esc(k)+"</td>"+"".join("<td>"+str(v[x])+"</td>" for x in ("n","P_errors","E_errors","N_errors","X_errors"))+"</tr>" for k,v in result["subject_strata_descriptive"].items())
    return f'''<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>P131 — 20 soru incelemesi</title><style>
body{{font:16px/1.55 system-ui,Segoe UI,sans-serif;background:#f4f6f8;color:#142638;margin:0;padding:32px}}
main{{max-width:1200px;margin:auto}}h1{{font-size:30px}}h2{{font-size:20px;overflow-wrap:anywhere}}
article,section{{background:white;padding:24px;margin:24px 0;border:1px solid #dbe2e8;border-radius:10px}}
article.broken{{border-left:6px solid #aa3939}}article.fixed{{border-left:6px solid #257659}}
table{{width:100%;border-collapse:collapse;margin:18px 0;font-size:14px}}th,td{{border:1px solid #dbe2e8;padding:9px;text-align:left;vertical-align:top}}
th{{background:#edf2f6}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f2f5f7;padding:16px;font:14px/1.6 Consolas,monospace}}
small{{display:block;color:#65717e}}summary{{cursor:pointer;font-weight:600}}details{{margin:14px 0}}a{{color:#145d98}}.question{{font-size:20px;font-weight:600}}
h2 span{{font-size:14px;margin-left:12px}}@media(max-width:760px){{body{{padding:12px}}article,section{{padding:12px}}table{{display:block;overflow:auto}}}}
@media print{{body{{background:white;padding:0}}article{{break-before:page}}details:not([open]){{display:none}}}}
</style><main id="top"><h1>P131 — 20 değişen soru</h1><p>25 Kasım 2026 · Ajan incelemesi · P21 sabit · Yeni eğitim ve model çıkarımı yok</p>
<section><h2>Teşhis ve sınırları</h2><pre>{esc(intro)}</pre><p>P: düz metin · E: örtük yokluklu olay tablosu · N: açık yokluklu tablo · X: bozulmuş bağ kontrolü. Olasılıklar yalnız dört seçenek içinde normalize edilmiştir; kalibre edilmiş güven değildir.</p></section>
<section><h2>20 sorunun tamamı</h2><table><tr><th>No</th><th>Kimlik</th><th>Soru</th><th>Referans</th><th>P</th><th>N</th><th>Değişim</th></tr>{''.join(nav)}</table></section>
{''.join(cards)}
<section><h2>Bütün 256 özne sorusunda betimsel kontrol</h2><p>s=özne, o=nesne grubu, v=eylem. Sayılar hata sayısıdır; aile içi bağlı örneklerdir. Sonradan seçilmiş bu kırılımlar nedensellik veya bağımsız anlamlılık testi değildir.</p>
<table><tr><th>Kırılım</th><th>Soru</th><th>P hatası</th><th>E hatası</th><th>N hatası</th><th>X hatası</th></tr>{strata}</table></section>
<section><h2>Yol haritası</h2><pre>{esc(result['roadmap'])}</pre></section></main></html>'''
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path);args=ap.parse_args();main(args.output)

