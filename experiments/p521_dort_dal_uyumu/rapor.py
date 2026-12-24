"""İç TRAIN karşılaştırması. Erteleme, gerçek düzeltme ve gerileme ayrı gösterilir."""


def report(r,out):
    def num(v):
        return f"{v:,}".replace(",",".")
    def text(row):
        return "| "+" | ".join(num(x) if type(x)==int else str(x) for x in row)+" |"
    def percent(c):
        n=c["single_hit"]+c["wrong_single"]
        return ("%"+f"{100*c['single_hit']/n:.2f}".replace(".",",")) if n else "—"
    def table_header(labels):
        return [text(labels),"|---|"+"---:|"*(len(labels)-1)]
    modes={"E":"P520 E","dar":"Dar","genis":"Geniş"}
    by={(z["scope"],z["mode"]):z for z in r["groups"]}
    t=r["totals"]
    lines=["# P521 · Dört dalda kök, tür, ek ve bağlam","",
           "**295.907 konumda P520 E yeniden üretildi.** 11.613 ana konumda iki yeni koşul karşılaştırıldı. "
           f"{num(t['changes'])} konumda en az bir koşul E’den farklı sonuç verdi. Diğer 284.294 konumda karar değişmedi.",""]
    for k in ("dar","genis"):
        g=by["ana",k]
        lines.append(f"- **{modes[k]}** koşulda 5.038 eski doğrunun {num(g['retained'])} tanesi korundu. "
                     f"{num(g['fixed'])} yanlış doğrudan düzeldi, {num(g['deferred'])} yanlış ertelendi. "
                     f"{num(g['lost_to_wrong'])} eski doğru yanlışa döndü, {num(g['lost_to_silent'])} eski doğru ertelendi.")
    lines+=["","## Sonuçlar","",
            *table_header(["Kapsam ve koşul","Tek","Doğru","Yanlış","Teklerde uyum","Çoklu","Çelişki","Sessiz","Ölçülemeyen tek"])]
    for g in r["groups"]:
        lines.append(text([g["scope"]+" · "+modes[g["mode"]],g["single"],g["single_hit"],g["wrong_single"],
            percent(g),g["multi"],g["conflict"],g["silent"],g["single"]-g["single_hit"]-g["wrong_single"]]))
    lines+=["","Uyum yalnız kaynak yoluna erişilebilen tek öneriler içinde hesaplandı. "
            "8.050 aday eksiği ve diğer 468 kapsam dışı konum yanlış seçici kararı sayılmadı.","",
            "## Dallar","",
            *table_header(["Dal ve koşul","Konum","Doğru tek","Yanlış tek","Doğru kaybı","Yanlıştan doğruya",
                           "Yanlıştan sessize","Çokludan doğruya","Çokludan yanlışa","Çoklu destek kaybı"])]
    for g in r["branches"]:
        lines.append(text([g["scope"]+" · "+modes[g["mode"]],g["n"],g["single_hit"],g["wrong_single"],
            g["lost"],g["fixed"],g["deferred"],g["multi_correct"],g["multi_wrong"],g["multi_missed"]]))
    lines+=["","## Önceki seçimler ve korumalar","",
            *table_header(["Koşul","Ortak seçici","Olası düzeltme","Eski doğruya ters","Yeni risk","Kişiyle çelişki / 1.834",
                           "Zarf kaybı / 41","Panel riski / 257"])]
    for k,label in modes.items():
        g=by["tümü",k]
        p=r["protection"][k]
        lines.append(text([label,g["selector"],g["corrected"],g["harmed"],g["new_harm"],
                           p["person_loss"],p["adv_loss"],p["panel_risk"]]))
    lines+=["","Seçiciye ilişkin sütunlar eski teklifin üzerine yazılsaydı oluşabilecek etkiyi gösterir. "
            "Yeni risk, E koşulunda görülmeyen yeni ters önerileri sayar. P520’den gelen kayıplar ayrı tutulur.",
            "","100 eski çelişki karara zorlanmadan ayrı izlendi. Bunların 11’i ana gruptadır. "
            "Tamamı çelişki olarak korundu. Bu durum bir çözüm başarısı sayılmaz.",""]
    for k in ("dar","genis"):
        z=by["ana",k]
        hazard=z["lost"] or z["new_wrong"] or z["new_harm"] or z["multi_missed"]
        status=("Yeni kayıp veya risk var." if hazard else
                "Geriye dönük incelemeye aday." if z["fixed"] or z["multi_correct"] else "Doğrudan doğru kazanımı yok.")
        lines.append(f"- {modes[k]} koşulda ana gruptaki doğru tek sayısının E’ye göre değişimi {z['single_hit']-5038:+d}. {status}")
    lines+=["","## Kapsam","",
            f"{len(r['checks'])} yapay sınama geçti. İz taraması {r['scan_seconds']:.2f} sn, "
            f"kaynak ve tablo işlemleri {r['review_seconds']:.2f} sn sürdü. "
            "Aynı TRAIN üzerinde seçilmiş grupların geliştirme incelemesidir. Bağımsız başarı iddiası yok. "
            "P21, etiketler ve fiziksel seçimler korundu. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.","",
            " · ".join(f"[{label}]({file})" for label,file in (
            ("Koşullar","kosullar.tsv"),("Dallar","dallar.tsv"),("Ana grup","ana_11613.tsv"),
            ("Eski doğrular","koruma_5038.tsv"),("Çelişkiler","celiski_100.tsv"),("Değişiklikler","degisimler.tsv"),
            ("Girdiler","girdiler.json"),("Denetimler","kontroller.json"),("Sonuç","result.json"),("Makbuz","receipt.json")))]
    return "\n".join(lines)+"\n"
