"""Kaynak eşleşmesi ile dilsel incelemeyi ayrı tut."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .etiket import CATEGORIES
from .hazirla import ROLES,table


def labels(out,group):
    lines=["# 403 eski kayıp · Kaynak incelemesi","",
        f"Önceki tek yönlü kuralın 403 kaybından {group['unchanged']} konumda P185 seçimi ile kaynak eşleşiyor. "
        f"Yeni bağlam önerisi {group['repeat']} kaybı tekrar ediyor. "
        f"Bu adreslerden {group['inner_overlap']} tanesi P543 A’nın ayrılmış rollerinde de var. İki grubu toplama.","",
        "Aşağıdaki sınıflar inceleme önceliği belirleyen ajan taslaklarıdır. "
        "Kaynak etiketleri değiştirilmedi. Karşıt etiketler farklı cümle görevlerinden de kaynaklanabilir.",
        "","| İlk inceleme nedeni | Konum |","|---|---:|"]
    for code,text in CATEGORIES.items():
        lines.append(f"| {text} | {group['categories'].get(code,0)} |")
    lines+=["",f"Aynı sözcük ve hemen sağındaki sözcük için iki tür görülen {group['mixed']} eski kayıp var. "
           f"Bunların {group['tight']} tanesinde aynı kök ve aynı çekimle karşıt örnek bulundu. "
           "Sağdaki adayın türü, iki sözcük arasında niteleme ilişkisi bulunduğunu tek başına göstermez.",
           "",f"Öncelikli inceleme listesinde {group['flagged']} konum var. Liste karşıt etiketli ikilileri, "
           "olası nitelemeleri ve tekrarlanan kayıpları içeriyor.","","## Örnek bağlamlar",""]
    rows=table(out/"kayip_403.tsv")
    for k,name in CATEGORIES.items():
        chosen=[w for w in rows if w["category"]==k][:3]
        if not chosen:
            continue
        lines+=["### "+name,""]
        for r in chosen:
            snippet=r["context"].replace("<","&lt;").replace(">","&gt;")
            lines.append("- "+r["address"]+" · "+snippet+" · "+r["why"])
        lines.append("")
    return "\n".join(lines)


def report(result,out):
    inn=result["inner"]
    a=inn["assessment"]["all"]
    v=result["losses"]
    p=result["panel"]["all"]
    atomic(out/"ETIKETLER.md",labels(out,v))
    lines=["# P548 · -DIK için iki yönlü karşılaştırma","",
           f"Ana 7.053 konumda {a['paired']} tam çiftli konum var. P543 A’ya göre "
           f"{a['gain']} kazanım ve {a['loss']} kayıp, net {a['net']:+d}.",
           f"P547’nin 403 kaybının {v['repeat']} tanesi tekrarlandı. 489 panel eşleşmesinin "
           f"{p['exact']} tanesinde kanonik anahtar ve kimlikler korundu.",
           f"Önceki sıfat-fiil seçimi devralınmadan {p['cold_exact']} eski eşleşme yeniden bulundu.","",
           ("**Koruma hedefi sağlandı.**" if result["preserves_489"] else "**Koruma hedefi sağlanmadı.** Kayıplar tabloda tutuldu."),
           "Yalnız çevrimdışı öneriler hesaplandı. Yeni ağırlık, eşik, kaynak düzeltmesi veya kabul kararı uygulanmadı.","",
           "## P543 A · Ayrılmış kayıtlar","",
           "| Rol | Tümü | İki tür | Tam çiftli konum | Çift sayısı | İlk tercih çift dışında | Önce | Sonra | Kazanım | Kayıp | Farklı uyuşmazlık |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for role in (*ROLES,"all"):
        x=inn[role]["all"]
        cols=("n","both","paired","pair_count","first_outside","before","after","gain","loss","other")
        lines.append("| "+role+" | "+" | ".join(str(x[k])for k in cols)+" |")
    lines+=["","İki tür, -DIK içeren hem ad hem sıfat sonucunun bulunduğu konumları sayar. "
        "Tam çiftte kök, önceki türetmeler ve iyelik aynıdır. Bir konumda birden fazla çift olabilir. "
        "Toplam eşleşmeler rolün tamamına aittir. Ana rol assessment, fit ve threshold yardımcı karşılaştırmalardır.",
        "","## İlk seçime göre fırsat ve risk","",
        "| Rol | Yön | İlk seçim çiftte | Doğru başlangıç | Kaynak karşı aday | Kaynak bu çift dışında | Kazanım | Kayıp | Net |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for role in (*ROLES,"all"):
        for key,title in (("NOUN","Ad → sıfat-fiil"),("ADJ","Sıfat-fiil → ad")):
            x=inn[role][key]
            cols=("n","before","opportunity","gold_elsewhere","gain","loss","net")
            lines.append("| "+role+" | "+title+" | "+" | ".join(str(x[k])for k in cols)+" |")
    lines+=["","Kaynak karşı aday sütunu, yalnız türü değiştirerek kazanılabilecek örnekleri sayar. "
            "Bu sayı sıfırsa ilgili yönde düzeltme başarısı ölçülemez.",
            "","## 403 eski kayıp","",
            f"P185 başlangıcında {v['unchanged']} konum korunuyor, {v['repeat']} öneri kaynakla uyuşmuyor. "
            f"{v['flagged']} konum ayrıntılı etiket incelemesine ayrıldı. "
            "Kaynakla çelişki tek başına etiket hatası kanıtı sağlamaz.",
            "","## 515 konum · İki ayrı başlangıç","",
            "| Grup | Konum | P547 eşleşmesi | Yeni eşleşme toplamı | Tam korunan | Kazanım | Kayıp | Kimlik değişti | Önceki -DIK kararı olmadan korunan |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k,name in (("all","Tümü"),("DEV","DEV"),("P225","Web"),("original","İlk 484"),("five","P546 ekleri"),
                   ("three","Üç sıfat-fiil"),("near","Benzer kontroller"),("absent","Eksik yollar")):
        x=result["panel"][k]
        cols=("n","before","after","exact","gain","loss","id_change","cold_exact")
        lines.append("| "+name+" | "+" | ".join(str(x[c])for c in cols)+" |")
    lines+=["","İlk kol P547’den başlar. Son sütun ad ve sıfat-fiil için P185’ten başlar ve diğer iki P547 desenini korur. "
        "Gruplar kesişir. DEV’de kanonik yol, webde ayrıca kimlikler aranır. Tam koruma iki panelde de aynı anahtar ve aynı diziyi gerektirir.",
        "","Bu bir geliştirme denetimidir. P543 A, P185 ve panel ölçümleri farklı başlangıçlara aittir. "
        "Bağımsız test, üretim değişikliği veya BPE başarımı ölçülmedi.","",
        "[İki yön](iki_yon.tsv) · [Ayrıntılı çift puanları](aday_ciftleri.tsv) · [Öneri farkları](degisimler.tsv) · "
        "[403 inceleme](kayip_403.tsv) · [Etiket notları](ETIKETLER.md) · [Öncelikli inceleme](etiket_inceleme.tsv) · "
        "[515 kontrol](panel_515.tsv) · [Ölçümler](sonuclar.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
