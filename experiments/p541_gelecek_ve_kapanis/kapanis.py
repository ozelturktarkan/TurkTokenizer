"""P541 ölçümünden sonra kayıtlı envanter, erişim ve geçmiş geçişleri uzlaştır."""
from collections import Counter
from experiments.p511_bulunma_iyelik.olcum import export
from experiments.p521_dort_dal_uyumu.bag import FOUR
from .bag import BASE
from .dosya import save,atomic
from .hazirla import HISTORY, read, require, table, index, digest


def choice(joint):
    """Yalnız önceden seçili ortak koşul. Diğer kollar tanı içindir."""
    if joint["clean_gain"] and not joint["outside_changed"] and joint["retained"]==6981:
        return "ek41"
    return BASE


def reconcile(before,after,mode):
    cells=Counter()
    for a,b in before.items():
        z=after[a]
        cells[b["branch"],b["E_state"],z[mode+"_state"]]+=1
    rows=[dict(mode=mode,branch=code,previous=x,current=y,n=n)
          for (code,x,y),n in sorted(cells.items())]
    old=sum(n for (_,x,y),n in cells.items() if x=="doğru")
    retained=sum(n for (_,x,y),n in cells.items() if x==y=="doğru")
    new=sum(n for (_,x,y),n in cells.items() if x!="doğru" and y=="doğru")
    return rows,dict(mode=mode,old=old,retained=retained,lost=old-retained,gained=new,total=retained+new,
        from_multi=sum(n for (_,x,y),n in cells.items() if x=="çoklu" and y=="doğru"),
        from_wrong=sum(n for (_,x,y),n in cells.items() if x=="yanlış" and y=="doğru"),
        multi_to_wrong=sum(n for (_,x,y),n in cells.items() if x=="çoklu" and y=="yanlış"),
        scored=sum(n for (_,x,y),n in cells.items() if y in ("doğru","yanlış")),
        wrong=sum(n for (_,x,y),n in cells.items() if y=="yanlış"))


def close_review(out,summary):
    main=index(table(out/"ana_11613.tsv"))
    earlier=index(table(HISTORY["early"]))
    require(len(main)==11613 and main.keys()==earlier.keys() and all(
        all(main[a][k]==b[k] for k in ("branch","raw","context","gold","status","anchor","selector"))
        for a,b in earlier.items()),"P521 adresleri ve etiketleri")
    stats={z["mode"]:z for z in summary["breakdown"]}
    preferred=choice(stats["ek41"])
    mx={(z["scope"],z["mode"]):z for z in summary["groups"]+summary["branches"]}
    moves=[]
    timeline=[]
    for k in (BASE,"ek40","ek41"):
        rows,panel=reconcile(earlier,main,k)
        require(panel["old"]==5038 and panel["total"]==stats[k]["total"] and panel["scored"]==7632 and
                panel["wrong"]==stats[k]["open"] and sum(b["n"] for b in rows)==len(main),"P521 geçişleri "+k)
        moves.extend(rows)
        timeline.append(panel)
    export(out/"gecisler.tsv",moves,list(moves[0]))
    cards=read(HISTORY["cards"])
    inventory=table(HISTORY["branches"])
    votes={b["branch"]:b for b in table(HISTORY["votes"])}
    signals=table(HISTORY["signals"])
    require(cards["card_count"]==1315 and cards["branches"]==len(inventory)==len({z["dal"] for z in inventory})==62
            and len({z["feature"] for z in signals})==len(signals)==98 and len(votes)==18 and
            {z["dal"] for z in inventory if z["ortak_tarama"]=="kısmi"}==set(votes),"P416–P520 kapsamı")
    branches=[]
    for rec in inventory:
        code=rec["dal"]
        vote=votes.get(code,{})
        fields=dict(rec,p520_linked=vote.get("linked",""),p520_present=vote.get("present",""),
                    p541_panel="ana" if code in FOUR else "geçmiş kanıt" if vote else "ortak tarama dışında")
        for k in (BASE,"ek41"):
            m=mx.get((code,k),{})
            for key in ("n","single_hit","wrong_single","multi","conflict","lost","fixed"):
                fields[k+"_"+key]=m.get(key,"")
        branches.append(fields)
    export(out/"dal_denetimi_62.tsv",branches,list(branches[0]))
    for z in signals:
        z["observed"]=int(bool(z["train"]) and int(z["train"])>0)
        z["access"]="A3 yüzeyi" if z["a3"] else "ek girdi gerekli" if z["train"] else "ölçüm dışında"
    measured=[z for z in signals if z["train"]]
    direct=[z for z in measured if z["a3"]]
    require(len(measured)==12 and len(direct)==3 and all(z["diff"]=="0" for z in measured)
            and all(z["train"]==z["a3"] for z in direct),"P501 erişim")
    export(out/"isaret_denetimi_98.tsv",signals,list(signals[0]))
    general={r["group"]:r for r in table(HISTORY["novel"])}
    subset={name:{key:int(general[name][key]) for key in ("valid","matched","present","absent","roots")}
        for name in ("bilinen","yeni","yeni_cekim","yeni_sozluk_siki","yeni_yok_siki")}
    require(all(z["matched"]<=z["present"] and z["present"]+z["absent"]==z["valid"]
                for z in subset.values()),"P503 geçmiş kapsam")
    dictionary=read(HISTORY["dictionary"])
    lex=read(HISTORY["lexical"])["totals"]
    owner=read(HISTORY["owner"])["totals"]
    guards=read(HISTORY["guards"])["totals"]
    require(lex["pending"]==0 and owner["correct_kept"]==69 and
            guards["protected"]==summary["totals"]["persons"]==1834 and
            guards["adverbs"]==summary["totals"]["adverbs"]==41,"Eski paneller")
    result=dict(phase="P541",run=out.name,recommended=preferred,production_changed=False,training_applied=False,
        agent_draft=True,independent_evaluation=False,auto_adoption=False,gate_changed=False,bpe_applied=False,
        counts=dict(cards=cards["card_count"],families=cards["language_families"],branches=len(branches),
            partial=len(votes),not_adapted=len(branches)-len(votes),spelling=cards["spelling"],gaps=cards["gaps"],
            with_reference=sum(int(z["present"])>0 for z in votes.values()),signals=len(signals),
            measured=len(measured),observed=sum(z["observed"] for z in signals),a3=len(direct)),
        direct=[r["label"] for r in direct],routes=dict(Counter(z["route"] for z in signals)),
        legacy=dict(roots=dictionary["combined_roots"],pairs=dictionary["combined_pairs"],
                    tdk_words=lex["queries"],linked=lex["supported_words"],positions=owner["positions"],
                    kept=owner["correct_kept"],people=guards["protected"],adverbs=guards["adverbs"]),
        timeline=timeline,unseen=subset,coverage={g:mx[g,preferred] for g in ("tümü","ana",*FOUR)},
        guards=summary["protection"][preferred],files={key:digest(f)
                   for key,f in HISTORY.items()})
    save(out/"kapanis.json",result)
    atomic(out/"KAPANIS.md",render(result))
    return result


def num(v):
    return f"{v:,}".replace(",",".")


def render(result):
    c=result["counts"]
    d=result["legacy"]
    g=result["guards"]
    total=result["coverage"]["tümü"]
    main=result["coverage"]["ana"]
    ref=result["recommended"]
    lines=["# TürkTokenizer · Genel morfoloji kapanış denetimi","",
        f"İzleyen karşılaştırmalar için öneri **{ref}**. Dört dalda {num(main['single_hit'])} eşleşme, "
        f"{num(main['wrong_single'])} uyuşmazlık var. Bu tercih yalnız geliştirme kaydıdır. P21 üretim sürümü korunuyor.",
        "","[P541 raporu](SONUC.md) · [62 dal](dal_denetimi_62.tsv) · [98 işaret](isaret_denetimi_98.tsv) · "
        "[P521 geçişleri](gecisler.tsv) · [Denetim kaydı](kapanis.json)","","## Neler birlikte çalıştı?","",
        f"- P416’da {num(c['cards'])} kart ve {c['families']} dil ailesi var. {c['spelling']} yazım önerisi ve "
        f"{c['gaps']} eski aday eksiği ayrı kontrol olarak kalıyor.",
        f"- P520 kaydında {c['branches']} dalın {c['partial']} tanesi kısmi kanıtla öneri verdi. "
        f"{c['with_reference']} dalda kaynak yolunun bulunduğu örnek var. {c['not_adapted']} dal ortak taramaya uyarlanmadı. "
        "P541’de dört dalın son kararları karşılaştırıldı. Kural değişikliği yalnız K16.2 için önerildi.",
        f"- P501’in {c['signals']} tanımından {c['measured']} tanesi ölçüldü, {c['observed']} tanesi görüldü. "
        f"A3’e doğrudan açık {c['a3']} yüzey işareti var. "+", ".join(result["direct"])+
        ". Komşuların tüm adaylarını kullanan kurallar için çağrı anında aynı bilgiye erişim henüz gösterilmedi.",
        f"- P505 sözlük incelemesi {d['roots']} kök ve {d['pairs']} madde–tür çifti içeriyor. P509’da "
        f"{d['tdk_words']} önerinin {d['linked']} tanesine sözlük desteği bulundu. P513’te {d['positions']} konumda "
        f"{d['kept']} eski doğru korundu. Sözlükte bulunmak cümledeki seçimi tek başına doğrulamıyor.",
        "","## Aynı adreslerde P521 başlangıcından bugüne","",
        "P521 E koşulunda 11.613 konumun 7.230’unda tek öneri puanlanıyordu. 5.038 eşleşme ve 2.192 uyuşmazlık vardı. "
        "Bugünkü payda 7.632. Aşağıda her satır P521 E ile doğrudan karşılaştırılır.",
        "","| Koşul | Eski eşleşmelerden kalan | Kayıp | Yeni eşleşme | Çokludan eşleşme | Çokludan uyuşmazlık | Toplam eşleşme | Uyuşmazlık |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for z in result["timeline"]:
        lines.append(f"| {z['mode']} | {num(z['retained'])} | {z['lost']} | {num(z['gained'])} | "
                     f"{z['from_multi']} | {z['multi_to_wrong']} | {num(z['total'])} | {num(z['wrong'])} |")
    lines.extend(["",f"Tam TRAIN kapsamındaki {num(total['n'])} uygun konumun {num(total['single'])} tanesinde tek, "
        f"{num(total['multi'])} tanesinde çoklu öneri var. {total['conflict']} çelişki ve {num(total['silent'])} "
        "önerisiz konum var. Önerisiz konumlar gerçek BPE sayısı olarak kullanılamaz.",
        f"Seçilen karşılaştırmada {g['persons']} kişi kontrolünde {g['person_loss']}, {g['adverbs']} zarf kontrolünde "
        f"{g['adv_loss']} kayıp var. {g['matched_panel']} kayıtlı seçici eşleşmesinde {g['panel_risk']} risk görülüyor. "
        "Eski kayıplar sayımlara dahil. Paneller kesişebilir.","","## Görülmemiş sözcükler","",
        "P503’teki eski seçicinin kayıtlı sonuçlarıdır. Satırlar kesişir. Bu koşuda yeni model puanlanmadı.","",
        "| P503 grubu | Konum | Adayda var | Adayda yok | Tam eşleşme |","|---|---:|---:|---:|---:|"])
    for k,title in zip(("bilinen","yeni","yeni_cekim","yeni_sozluk_siki","yeni_yok_siki"),
                       ("Bilinen yazım","Yeni yazım","Bilinen kök ve yeni çekim","Yeni kök, sözlükte","Yeni kök, sözlük dışında")):
        z=result["unseen"][k]
        lines.append(f"| {title} | {num(z['valid'])} | {num(z['present'])} | {num(z['absent'])} | {num(z['matched'])} |")
    lines.extend(["","## Karar sınırları","",
        "1. Kapanış, ortak tarama ve tekrarlı TRAIN incelemesini özetliyor. Etiket kuşkuları ve kapsam açıkları korunuyor. Tüm dalların çözüldüğü veya bağımsız başarı elde edildiği söylenemez.",
        "2. Eğitim için kullanıcı kararı bekleniyor. İlk karşılaştırmada P21 adayları sabit kalmalı. A3’ün mevcut girdileriyle üretilebilen özellikler ayrı sınanmalı. Her A3 sürümü için A2 ayrıca kalibre edilmeli. Doğru kabul, yanlış kabul, aday eksiği ve BPE’ye dönüş ayrı ölçülmeli.",
        "3. P200’deki %0,753 göreli kayıp azalması, küçük modelin haber devamı görevine aitti. P201’de farklı bir modelde hibrit kolun kaybı %1,135 daha yüksekti. Bu rapor dil modeli kazancı ölçmüyor. Sonraki model karşılaştırmasında aynı bütçe, aynı hedefler ve örtüşmesi denetlenmiş yeni belgeler kullanılmalı.",
        "","Eğitim, yeni TDK sorgusu, kapalı TEST kullanımı, otomatik aktarım ve üretimde BPE değişikliği yapılmadı."])
    return "\n".join(lines)+"\n"
