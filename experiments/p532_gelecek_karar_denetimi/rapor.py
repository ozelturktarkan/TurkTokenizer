"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES, REASONS

NAMES={"ek31":"P531 ek","kapali32":"17 değişim kapalı","dar32":"Dar","yerel32":"Yerel karşılaştırma","ek32":"Ortak"}


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(data,out):
    m={(r["scope"],r["mode"]):r for r in data["groups"]+data["branches"]}
    totals=data["totals"]
    def row(*cells):
        lines.append("| "+" | ".join(fmt(c) if isinstance(c,int) else str(c) for c in cells)+" |")
    def header(*cells):
        lines.append("")
        row(*cells)
        row("---",*(["---:"]*(len(cells)-1)))
    lines=["# P532 · Başlık tekrarı ve yan cümle bağları",""]
    for k in ("dar32","yerel32","ek32"):
        c=m["ana",k]
        lines.append(f"- **{NAMES[k]}** koşulunda üç kayıptan {c['fixed']} tanesi geri geldi. "
                     f"14 kazanımın {m['etkin koruma',k]['single_hit']} tanesi korundu. "
                     f"Yeni kayıp {c['lost']}, net {c['fixed']-c['lost']:+d}. "
                     f"Toplam {fmt(c['single_hit'])} eşleşme.")
    review=data["review"]
    lines+=["","## Beş koşul","",
            "P531 ek temel alındı. Kapalı koşul P530 kararlarına döner. Yerel karşılaştırma başlığın iki "
            "kullanımını ayrı değerlendirir. Ortak koşul, soru ve tekrar kanıtını da kullanır."]
    header("Koşul","Geri geldi / 3","Korundu / 14","Sabit / 6.750","Korundu / 6.764","Kayıp","Net","Toplam / 7.632","Gelecekte açık")
    for k in MODES:
        c=m["ana",k]
        row(NAMES[k],c["fixed"],m["etkin koruma",k]["single_hit"],m["sabit koruma",k]["single_hit"],
            c["retained"],c["lost"],f"{c['fixed']-c['lost']:+d}",c["single_hit"],m["gelecek",k]["wrong_single"])
    lines+=["","## Üç kayıp ve yinelenen soru","",
            "İlk soru ayrı kontroldür. İkinci kullanım üç kaybın içindedir. Doğru ve yanlış ifadeleri "
            "ilk kaynak yoluyla eşleşmeyi gösterir."]
    header("Konum","Bağlam","P531","Dar","Yerel","Ortak")
    import json
    from .hazirla import table
    cases=table(out/"kayip_3.tsv")
    pair=table(out/"baslik_cifti_2.tsv")
    listed={r["address"] for r in cases}
    for r in cases+[v for v in pair if v["address"] not in listed]:
        row(r["address"],r["context"].replace("|","¦"),*(r[k+"_state"] for k in ("ek31","dar32","yerel32","ek32")))
    lines+=["","İki soru için önerilen yolların son türü ve kaynakla eşleşmesi aşağıdadır. "
            "Farklı kaynak etiketleri nedeniyle ortak bir kararın ikisine de eşleşmesi mümkün değil."]
    header("Koşul",pair[0]["address"],pair[1]["address"],"Aynı yol","Eşleşme / 2")
    row("Kaynak",*(json.loads(r["gold"])[-1] for r in pair),"hayır","—")
    for k in MODES:
        row(NAMES[k],*(json.loads(json.loads(r[k])[0])[-1] for r in pair),
            "evet" if pair[0][k]==pair[1][k] else "hayır",m["soru çifti",k]["single_hit"])
    lines+=["","## 17 kararın dağılımı"]
    header("Grup","Konum","Önceki kayıp","Önceki kazanım","Dar geri aldı","Yerel geri aldı","Ortak geri aldı","Ortak kayıp")
    for code,title in REASONS.items():
        c=m[code,"ek31"]
        row(title,c["n"],c["wrong_single"],c["single_hit"],m[code,"dar32"]["fixed"],
            m[code,"yerel32"]["fixed"],m[code,"ek32"]["fixed"],m[code,"ek32"]["lost"])
    lines+=["","## Olası kaynak sorunları","",
            f"Tekil işaretli konum sayısı {review['total']}. P531’de bu konumların {review['prior_open']} tanesi açık, "
            f"{review['prior_matched']} tanesi eşleşmişti. Ortak koşulda {review['still_open']} uyuşmazlık sürüyor. "
            "İşaretler örtüşebilir. Kaynak yolları korunur ve inceleme önerileri puanlamadan çıkarılmaz."]
    header("İşaret","Konum","Önce açık","Geri geldi","Kayıp","Sonra açık")
    for item in review["counts"]:
        row(item["topic"],item["n"],item["prior_open"],item["fixed"],item["lost"],item["still_open"])
    lines+=["","## Kontroller","",
            "P531’in 77 ayrı kontrolü ve 77 kaynak işareti farklı listelerdir. Toplamda her konum bir kez sayılır."]
    header("Koşul","Ayrı / 77","Önceki / 40","Diğer / 36","Bulunma / 2","Çoğul baş / 14","Eski inceleme / 14",
           "Kısa bağlam / 10","Kaynak işareti / 77","Kök eksiği","Dış değişim")
    for k in MODES:
        row(NAMES[k],*(m[group,k]["single_hit"] for group in
            ("ayrı","önceki kırk","diğer kazanım","bulunma","çoğul baş","kaynak izleme","eş bağlam","eski işaret")),
            m["eksik",k]["gap"],m["diğer",k]["changed"])
    lines+=["","## Tüm uygun konumlar",
            "",f"{fmt(totals['sentences'])} cümlede {fmt(totals['tokens'])} metin konumu, "
            f"{fmt(totals['eligible'])} uygun konum. {fmt(totals['primary'])} ana, {fmt(totals['comparison'])} dış konum.",
            f"Kaynak yolu bulunan {fmt(totals['present'])}, aday eksiği bulunan {fmt(totals['gap'])}, "
            f"diğer {fmt(totals['outside'])} konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir."]
    header("Alan ve koşul","Uygun","Tek doğru","Tek yanlış","Tek ölçülemedi","Tek doğruluk","Çoklu","Çelişki","Sessiz","Değişim")
    for scope in ("ana","diğer","tümü"):
        for k in MODES:
            c=m[scope,k]
            n=c["single_hit"]+c["wrong_single"]
            ratio=("%"+format(100*c["single_hit"]/n,".2f").replace(".",",")) if n else "—"
            row(scope+" · "+NAMES[k],c["n"],c["single_hit"],c["wrong_single"],c["single"]-n,ratio,
                c["multi"],c["conflict"],c["silent"],c["changed"])
    lines+=["","## Eski kontroller","",
            "Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır."]
    header("Koşul","Kişi dışı / 1.834","Zarf farkı / 41","Panel riski / 257","Doğru / 17 risk","Seçici sayısı","Olası düzeltme","Ters öneri")
    for k in MODES:
        p=data["protection"][k]
        c=m["tümü",k]
        row(NAMES[k],p["person_loss"],p["adv_loss"],p["panel_risk"],p["union_fixed"],
            c["selector"],c["corrected"],c["harmed"])
    lines+=["",f"{len(data['checks'])} yapay sınama geçti. Tarama {data['scan_seconds']:.1f} saniye, "
            f"kaynak ölçümü {data['review_seconds']:.1f} saniye sürdü. "
            "Mevcut TRAIN üzerindeki bu karşılaştırma bağımsız başarı ölçümü değildir. Eğitim ve üretim değişikliği yok.",
            "","## Dosyalar","",
            "- [17 karar](etkin_17.tsv) · [Üç kayıp](kayip_3.tsv) · [14 kazanım](kazanim_14.tsv) · [Dört grup](dort_grup.tsv)",
            "- [Koruma](koruma_6764.tsv) · [77 kontrol](ayri_77.tsv) · [Önceki 40](onceki_40.tsv) · [Diğer kazanımlar](diger_36.tsv) · [Bulunma](bulunma_2.tsv)",
            "- [İki soru](baslik_cifti_2.tsv) · [77 eski işaret](eski_isaret_77.tsv) · [375 önceki açık](onceki_acik_375.tsv)",
            "- [Kaynak adayları](kaynak_adaylari.tsv) · [İşaretler](kaynak_ozeti.tsv) · [Kısa bağlam](sekilde_10.tsv)",
            "- [Tüm değişimler](tum_degisimler.tsv) · [Ortak koşul sonrası açıklar](acik_kalan.tsv)",
            "- [Çoğul başlar](cogul_bas_14.tsv) · [Kaynak incelemesi](kaynak_inceleme_14.tsv) · [Kök eksikleri](kok_eksigi_2.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Kaynak](kaynak_9.tsv) · [Etiket farkları](etiket_8.tsv) · [Çelişkiler](celiski_100.tsv)",
            "- [Ortak koşul değişimleri](degisimler.tsv) · [Ortak koşul kayıpları](kayiplar.tsv) · [Gerekçeler](gerekceler.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
