def render(r):
    a,b=r["source"]["P21"],r["source"]["P180"]
    u,v=r["units"]["P21"],r["units"]["P180"]
    passed=(b["correct"]>a["correct"] and all(b[k]<=a[k] for k in ("wrong","unknown"))
            and all(v[k]<=u[k] for k in ("wrong","unknown")))
    result=("Bu DEV ölçümünde daha fazla doğru kabul ve risk bütçesine uyum."
            if passed else "Bu ölçümde daha fazla doğru kabul ve risk bütçesi birlikte sağlanamadı.")
    rows=["# P180 · Tüm kaynak sözcüklerinde P21 ve toplu A2 denemesi","",result,"",
          "| Tekrar kullanılan DEV | P21 | P180 |","|---|---:|---:|"]
    for k,title in (("words","Kaynak sözcüğü"),("correct","Referansla uyumlu tam yol kabulü"),
                    ("wrong","Referansla uyuşmayan kabul"),("unknown","Referansı belirsiz kabul"),
                    ("bpe","BPE"),("split","Birden çok birime bölünmüş kaynak sözcüğü"),
                    ("partial_morph","Bölünmüşlerin içinde kısmi morfolojik çıktı")):
        rows.append(f"| {title} | {a[k]} | {b[k]} |")
    rows+=["","| P21’den P180’e değişen kabuller | Eklenen | Kalkan |","|---|---:|---:|"]
    for k,title in (("correct","Doğru"),("wrong","Uyuşmayan"),("unknown","Belirsiz")):
        rows.append(f"| {title} | {r['paired'].get(k+'_eklenen',0)} | {r['paired'].get(k+'_kalkan',0)} |")
    f=r["funnel"]
    rows+=["","## P21’de 23.478 sözcüğün izlediği yollar","",
           "| Kaynak sözcüğü | Morfolojik kabul | BPE veya ayrı yönlendirme |","|---|---:|---:|"]
    for k,title in (("dogru_yol","A3 doğru tam yolu seçti"),("secim_uyusmaz","Referans adayı var, başka yol seçildi"),
                    ("aday_eksik","Referans yolu adaylarda yok"),("referans_belirsiz","Tam eşleşen birimde belirsiz referans"),
                    ("EXACT_NON_MORPH","Doğrudan morfoloji dışı sözcük"),("SPLIT_SOURCE_TOKEN","Bölünmüş kaynak sözcüğü")):
        rows.append(f"| {title} | {f.get(k+'_kabul',0)} | {f.get(k+'_ret',0)} |")
    rows+=["","174 uyuşmaz kabulün 122’sinde kök veya başlangıç sözcük türü farklı. Diğer 52’sinde aynı kök ve başlangıç türüyle ek zinciri veya son tür farklı. Kökü/türü farklı olanlarda ek zinciri de farklı olabilir. Bunlar donmuş yarı otomatik referansla karşılaştırmadır.",
           "","## Toplu A2 nasıl ölçüldü?","",
           f"İç TRAIN’de {r['train']['documents']} belgeden {r['train']['examples']} çözümlenmiş, kabule uygun sözcük için P21 ailesinin kayıtlı önerileri kullanıldı. "
           "Aynı yüzey ve yol, kök ve tür, ek zinciri ve aday sayısına göre her belgenin öneri doğruluğu bir kez oy verir. "
           "Az belgeyle görülen grupların oranı genel orana doğru yumuşatılır. Dört sinyalin P21 güven puanına katkısı "
           f"24 CALIB fit belgesindeki {r['fit_examples']} belge dışı temel kapı tahmininden öğrenildi. Eşik ayrı 17 belgede, yanlış ve belirsiz kabul bütçeleri hem kaynak sözcüğü hem birim sayımında ayrı tutulup doğru kaynak kabulü en çok olacak şekilde seçildi. "
           "Tek tarif ve eşik DEV ölçümünden önce sabitlendi. Üretim P21’de kaldı.",
           "","[174 uyuşmaz kabul](P21-yanlis-kabuller.jsonl) · [Diğer eksik ve belirsiz çıktılar](P21-diger-kayitlar.jsonl) · [P180 ile değişen kararlar](P180-degisen-kararlar.jsonl) · [Sayısal döküm](result.json)"]
    return "\n".join(rows)+"\n"
