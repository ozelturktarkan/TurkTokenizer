"""P558 · Genel girdi hazırlığı ve yayımlanan dizinlerin ikinci denetimi."""
import csv
import gzip
from collections import Counter
from experiments.p543_kontrollu_a3.dosya import digest,read,table,require
from .hazirla import OUTPUTS,ROLES,RUN,FLAGS,A1
from .tarama import A2,A3,gate_stage


def check_files(out,tag):
    result=read(out/"sonuclar.json")
    plan=read(out/"egitim_taslagi.json")
    require(result["preparation"]==plan["preparation"]==tag and result["phase"]==plan["phase"]=="P558"
            and plan["components"]==result["components"]==read(RUN/"receipt.json")["components"]
            and plan["a1_contract_id"]==A1 and all(result[k]==plan[k]==v for k,v in FLAGS.items()),"Kayıt kimliği")
    require(not plan["a2"]["reuse_gate"] and plan["a2"]["requires_new_scores"] and
            plan["a3"]["model_id"] is plan["a2"]["model_id"] is None,"Eğitime geçiş kapalı")
    require(all(digest(out/k)==v for k,v in plan["files"].items()),"Dizin özetleri")
    protected={r["address"] for r in table(out/"korumalar.tsv")}
    require(len(protected)==result["protected"] and len(table(out/"ayrim.tsv"))==6,"Kontrol ve rol kapsamı")
    for r in table(out/"ayrim.tsv"):
        require(all(int(r[k])==0 for k in ("document","signature","old","folded")),"Rol kesişimi")
    require(sum(int(r["n"]) for r in table(out/"aday_kapsami.tsv"))==295907,"A1 sayımı")
    helpers=table(out/"yardimci_576.tsv")
    require(len(helpers)==576 and sum(int(r["draft_fit"]) for r in helpers)==plan["a3"]["helper_draft"]
            and int(helpers[-1]["row_stop"])==1494,"P17 taslak kapsamı")
    learned=set()
    seen=set()
    rows=0
    natural=0
    observed=Counter()
    with gzip.open(out/"a3_dizin.tsv.gz","rt",encoding="utf8",newline="") as fp:
        it=csv.reader(fp,delimiter="\t")
        require(tuple(next(it))==A3,"A3 sütunları")
        for i,(a,role,example,lo,hi,origin,scope,hold,fit) in enumerate(it):
            require(a not in seen and int(example)==i and int(lo)==rows and int(hi)>=rows+2 and
                    role in ROLES and hold in ("0","1") and (a not in protected or hold=="1")
                    and int(fit)==int(role=="ranker_fit" and hold=="0"),a+" A3")
            rows=int(hi)
            seen.add(a)
            observed[role]+=1
            if fit=="1":
                learned.add(a)
                natural+=rows-int(lo)
    require(len(seen)==210096 and rows==944360 and natural==plan["a3"]["candidate_rows"]
            and len(learned)==plan["a3"]["natural"] and learned.isdisjoint(protected),"A3 dizin kapsamı")
    require(observed=={r["role"]:r["examples"] for r in result["roles"]},"A3 rol sayıları")
    seen.clear()
    active=Counter()
    with gzip.open(out/"a2_havuz.tsv.gz","rt",encoding="utf8",newline="") as fp:
        it=csv.reader(fp,delimiter="\t")
        require(tuple(next(it))==A2,"A2 sütunları")
        for a,role,status,hold,stage in it:
            require(a not in seen and role in ROLES and hold in ("0","1") and
                    (a not in protected or hold=="1") and stage==gate_stage(role,hold=="1",status),a+" A2")
            seen.add(a)
            if stage in ROLES[1:4]:
                require(stage==role and a not in learned and a not in protected and hold=="0",a+" veri ayrımı")
                active[stage]+=1
    require(len(seen)==295907 and all(active[k]==v for k,v in plan["a2"]["pools"].items()),"A2 havuzları")
    require(all((out/k).is_file() and (out/k).stat().st_size for k in OUTPUTS),"Eksik çıktı")


def audit(out,tag):
    receipt=read(out/"receipt.json")
    require(receipt["preparation"]==tag and receipt["phase"]=="P558" and receipt["source_run"]==RUN.name
            and receipt["components"]==read(RUN/"receipt.json")["components"] and
            all(receipt[k]==v for k,v in FLAGS.items()) and set(receipt["outputs"])==set(OUTPUTS)
            and all(digest(out/k)==v for k,v in receipt["outputs"].items()),"P558 makbuzu")


def num(n):
    return format(n,",").replace(",",".")


def report(r):
    x=r["counts"]
    rows={row["role"]:row for row in r["roles"]}
    fit=rows["ranker_fit"]
    status="Dört rolün de kullanılabilir kayıtları var." if r["nonempty_pools"] else "Boş kalan rol var. Tarifi gözden geçir."
    lines=["# P558 · Genel eğitim hazırlığı","",
        f"{status} Eğitim ve A2 kalibrasyonu başlatılmadı. Bu rapor eski kararları ve yeni veri dizinlerini denetler.","",
        "## A1 · Donmuş P21","",
        f"{num(x['eligible'])} uygun TRAIN konumunda {num(x['present'])} erişilebilir kaynak yolu, "
        f"{num(x['gap'])} aday eksiği ve {num(x['outside'])} karşılaştırma dışı konum var. "
        "Aday eksiğini seçici hatasına yazmayın. 345.127 kimlik, sınırlar, sözlük ve BPE sabit.","",
        "## A3 ve A2 · Veri ayrımı","",
        "| Rol | Uygun | Aday eksik | P21 matris örneği | Ayrılan matris örneği | A3 taslağı | Kapı için ön havuz |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for row in r["roles"]:
        lines.append("| "+row["role"]+" | "+" | ".join(num(row[k]) for k in
            ("eligible","gap","examples","protected_examples","draft_fit","gate_pool"))+" |")
    lines+=["",f"Geçmiş A3 öğrenmesinde {num(fit['examples'])} doğal örnek var. Önerilen ayırmadan sonra "
           f"{num(fit['draft_fit'])} örnek ve {num(fit['draft_rows'])} aday satırı kalıyor. "
           f"576 yardımcı örnek ayrı doğrulandı. İçerik kontrolünden sonra {x.get('helper',0)} tanesi yardımcı taslakta kaldı.","",
           f"{num(r['protected'])} tekil izleme adresi ile aynı cümle ve içeriklerin toplamı "
           f"{num(r['blocked_sentences'])} cümle. 22 örnek ve bunların içindeki 17 kazanım, 146 kontroldeki "
           "142 ve 515 paneldeki 489 eşleşme kayıtlardan doğrulandı. Yeni model için henüz ölçüm yok.","",
           "Kapı ön havuzu P542 ortak kapsamındaki konumlardan kontrol cümleleri ve karşılaştırma dışı etiketler çıkarılarak sayıldı. "
           "Gerçek kabul olasılıkları, başvuru koşulları ve eşik için yeni A3 çıktıları gerekiyor. "
           "Eşik ve iç değerlendirme ayrı. A3 ve A2 sütunlarının kapsamı farklı.","",
           "## Eski P543 kararları · Daha önce görülmüş iç değerlendirme","",
           "| Kesit | Örnek | A | B | B kazancı | B kaybı |","|---|---:|---:|---:|---:|---:|"]
    names={"all":"Tümü","new_surface":"Yeni yüzey","new_root":"Yeni kök ve yüzey",
           "protected":"Koruma cümleleri","screened":"Diğer cümleler"}
    for w in r["inner"]:
        if w["role"]=="assessment":
            lines.append("| "+names[w["group"]]+" | "+" | ".join(num(w[k]) for k in ("n","A","B","gain","loss"))+" |")
    lines+=["","Yeni yüzey ve yeni kök, eski P543 öğrenme havuzuna göre tanımlı. Kesitler örtüşür. "
            "Yeni kök kesiti, yeni yüzeyde hem eski kaynakta hem aday havuzunda kökü görülmemiş ve türü sözlükte olan örnekleri kapsar.","",
            "## Eğitimden önce","",
            "1. Aynı taranmış eğitim dizininde bir temel A3 ve bir aday A3 tarifini birlikte kararlaştır. P543 A yalnız tarihsel referans.",
            "2. Her seçiciyi kendi A2 modeliyle eşleştir. P185 kapısını kopyalama. Eşik kararından sonra iç değerlendirmeyi raporla.",
            "3. P185 ile DEV ve P225 üzerinde doğru kabul, yanlış kabul, belirsiz kabul ve BPE dönüşü ile fiziksel kimlikleri karşılaştır. "
            "Bu paneller geliştirme amaçlı. Kapalı TEST kullanılmadı.","","## Kayıtlar",""]
    lines.extend(f"- [{f}]({f})" for f in (*OUTPUTS,"receipt.json") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
