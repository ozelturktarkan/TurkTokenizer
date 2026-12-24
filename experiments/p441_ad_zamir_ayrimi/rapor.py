"""P441 sonuç görünümü. Seçme, erteleme ve kaynak uyumu ayrı sayılır."""
from collections import Counter
from .ayrim import MODES,LABELS

NAMES={"aligned":"Aynı başta kişi uyumu","special":"Aynı kökte özel ilgi eki",
       "ambiguous":"Ad ve zamir ayrışmadı","unchanged":"Ek kanıt yok","no_link":"Bağ yok"}


def report(result):
    t=Counter(result["totals"])
    train={k:Counter(v) for k,v in result["train"].items()}
    design={k:Counter(v) for k,v in result["design"].items()}
    def header(title):
        return ["",title,"","| Ölçü | "+" | ".join(LABELS[m] for m in MODES)+" |","|---|---:|---:|---:|---:|"]
    def data(label,group,key):
        return "| "+label+" | "+" | ".join(str(group[m][key]) for m in MODES)+" |"
    f=train["form"]
    d=design["form"]
    lines=["# P441 · Ad ve zamir ayrımı","",
           f"**Kişi uyumu ve ek kanıtı** birlikte değerlendirildiğinde 23 bağdaki beş kaynak çiftinin "
           f"{f['focus_kept']} tanesi korundu. {f['focus_deferred']} odak bağlantısında etkin çift kalmadı. "
           f"Dokuz uyumsuz örneğin {d['risk']} tanesinde en az bir rakip kaldı. "
           f"{d['deferred']} örnekte karar ertelendi.","",
           "[Odak ve diğer değişimler](odak.json) · [TRAIN tablosu](inceleme.tsv) · [TRAIN izi](train.jsonl) · "
           "[Tasarım izi](tasarim.jsonl) · [Sayaçlar](result.json) · [Makbuz](receipt.json)","",
           "Bir çiftin ertelenmesi o çiftin yanlış olduğuna karar vermez. Hiçbir aday silinmedi. "
           "Sütunlar aynı kayıtlar üzerinde ölçüldü. Sayıları birbirine eklemeyin."]
    lines+=header("## 23 odak bağlantısı")
    for label,key in [("Korunan kaynak çifti / 5","focus_kept"),("Etkin ad rakibi / 56","focus_rivals"),
                      ("Bekletilen çift","focus_held"),("Hiç etkin çift kalmayan bağ","focus_deferred"),
                      ("Yalnız zamirli çift kalan bağ","focus_owner"),
                      ("Tek çift, kaynakla aynı","focus_single_source"),("Tek çift, kaynaktan farklı","focus_single_other")]:
        lines.append(data(label,train,key))
    lines+=["","Başlangıçta 17 bağın iki kaynak yolu ayrı ayrı vardı ancak birlikte yoktu. "
            "Bir baş etiketsizdi. Bu deney yeni çift kuramaz. Tablodaki sayılar etkin çift sayısıdır. "
            "Yıldız, kaynak çiftinin de bulunduğunu gösterir. Sıfır, tüm çiftlerin bekletildiği anlamına gelir.","",
            "| Adres | Tamlayan → baş | Gerekçe | P440 | Uyum | Uyum ve ek | Geniş |",
            "|---|---|---|---:|---:|---:|---:|"]
    for r in result["addresses"]:
        a,b=r["addresses"]
        values=" | ".join(str(r["sizes"][m])+("★" if r["retained"][m] else "") for m in MODES)
        note=" · etiketsiz" if r["retained"]["base"] is None else ""
        lines.append(f"| {a} → {b.split('/')[-1]} | {' → '.join(r['raw'])} | {NAMES[r['reason']]}{note} | {values} |")
    lines+=header("## Dokuz risk ve diğer tasarımlar")
    for label,key in [("Olumlu örnekte beklenen çift / 45","positive"),("Olumlu örnekte tek doğru çift","positive_single"),
                      ("Olumlularda tümü ertelenen","positive_deferred"),("Etkin riskli adres / 9","risk"),
                      ("Etkin riskli çift / 12","risk_pairs"),("Ertelenen riskli adres","deferred"),
                      ("Dokuz örnek dışında değişen beklenti","changes_outside")]:
        lines.append(data(label,design,key))
    lines+=["","Aşağıdaki dokuz olumsuz örnek P439 ve P440’ın 110 beklentisi içindedir. "
            "Her sütun ilgili adreste kalan çift sayısını gösterir.","",
            "| Kod | Metin | Gerekçe | P440 | Uyum | Uyum ve ek | Geniş |","|---|---|---|---:|---:|---:|---:|"]
    for r in result["risks"]:
        values=" | ".join(str(r["sizes"][m]) for m in MODES)
        lines.append(f"| {r['case']} | {r['text']} | {NAMES[r['reason']]} | {values} |")
    lines+=header("## TRAIN geneli")
    for label,key in [("Kaynakla aynı çift","kept"),("Kayıp","loss"),("Değişen bağ","changed"),
                      ("23 bağ dışında değişen","changed_outside"),("Kaynağı ölçülemeyen değişim","unscored_changes"),
                      ("Ertelenen çift","held"),("Tamamı ertelenen bağ","deferred"),
                      ("Çok çiftli bağ","multiple"),("Tek çiftli bağ","single"),
                      ("Tek çift, kaynakla aynı","single_source"),("Tek çift, kaynaktan farklı","single_other"),
                      ("P439 ve P440 kazanımları / 11","eleven"),("P419 baş tercihleri / 22","pilot")]:
        lines.append(data(label,train,key))
    lines+=["",f"{t['all']} TRAIN kaydının {t['live']} açık bağlantısında ölçüm yapıldı. "
            f"İki uçta da kaynak yolu bulunan {t['present']} bağ var. {t['gap']} bağda aday eksikti. "
            f"Diğer {t['outside']} bağ karşılaştırılamadı. {t['competition']} açık varsayımda ad ve zamir rekabeti saptandı.","",
            "## Yorum","",
            "Geniş erteleme, ad okuması taşıyan bütün rakip çiftleri bekletmenin maliyetini gösterir. "
            "Daha az riskli adres ile daha fazla çekimserlik birlikte okunmalı. "
            "Kaynakla uyumlu bir çiftin kaldığı durumda bile bağlantının doğruluğu ayrıca incelenmeli.","",
            f"{len(result['checks'])} sözleşme kontrolü geçti. Üç yazım ve 52 eski aday eksikliği kontrolü ayrı tutuldu. "
            "Bu koşu geliştirme kayıtlarına dayanır. P21, etiketler ve üretim kararları değişmedi. "
            "Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.",""]
    return "\n".join(lines)
