"""Sıfır payda ve kısmi sözlük kapsamı dâhil okunabilir koşu özeti."""
from collections import Counter


def report(result):
    t=result["totals"]
    groups=result["groups"]
    def g(k):
        return Counter(groups[k])
    def ratio(a,b):
        return f"{a}/{b}" if b else "ölçülemedi (0 örnek)"
    main,correct,fresh,opp,unseen=map(g,("all","correct","fresh","fresh_opportunity","inner_unseen"))
    sources=result["reference"]
    lines=["# P508 · TRAIN üzerinde -lık / -lik / -luk / -lük yumuşaması","",
        f"**{t['main']} ana konum** incelendi. Kayıtlı doğru önerilerden "
        f"{ratio(t['retained'],t['correct'])} özgün aday listesinde kaldı. "
        f"Bunların {correct['supported']} konumunda sözlük destekli görünüm, {t['competitors']} konumunda yeni rakip var. "
        f"{t['direct']} konumda yeni rakip doğrudan eski doğru yoldan çıkıyor.","",
        f"İnceleme geçmişinin dışındaki adlarda yüzey ölçütüne uyan {opp['n']} konumun "
        f"{opp['aligned']} tanesinde aynı tam anahtar elde edildi. "
        f"Tabanı ve türetilen adı birlikte yeni olan eşleşme sayısı {main['new_pair_aligned']} "
        f"({main['roots'].get('new_pair_aligned',0)} ayrı hedef kökü). "
        f"Bunların {main['new_pair_added_hit']} tanesi ham adaylarda ve P506 görünümlerinde yoktu.","",
        "## Doğru çözümlere etkisi","",
        f"- Ham tam yol {main['retained']} konumda var. Bunlardan {g('present')['rival']} konuma yeni rakip geliyor.",
        f"- Eski doğru önerilerde {correct['soft']} geçerli fiziksel sınır, "
        f"{correct['existing_only']} yalnız önceki okumalar ve {correct['uncovered']} kanıtsız sınır var.",
        f"- Zorunlu yeniden yazım varsayımında {correct['rewrite_risk']} doğru öneri kaynak anahtarından ayrılırdı. "
        "Bu sayı önceden var olan alternatifleri de içerir.",
        f"- Doğru seçime rakip oranı, kuralın sözlük desteği bulduğu doğru öneriler içinde "
        f"{ratio(correct['rival'],correct['supported'])}. Yeni rakip ile gerçekleşmiş seçim hatası farklı ölçülerdir.",
        f"- Eksik ham yollarda {g('absent')['added_hit']} yeni yapısal eşleşme var. "
        f"Ana grupta {main['chosen_hit']} eşleşmenin dayanağı kayıtlı öneri, {main['other_only']} eşleşmenin dayanağı yalnız başka aday. "
        "Kayıtlı önerisi olmayanlar bu son iki sayıya girmez.","",
        "## Konum ve kök sayıları","",
        "| Küme | Konum | Kök | Uygun sınır | Destek | Tam eşleşme | Eşleşen kök | Yeni eşleşme | Yeni rakip | Desteksiz |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    labels=[("all","Ana grup"),("present","Ham hedef var"),("absent","Ham hedef yok"),
            ("correct","Doğru öneri"),("different","Farklı öneri"),("outside91","91 dışında kök"),
            ("fresh","İnceleme dışında kök"),("fresh_correct","Bunlarda doğru öneri"),
            ("inner_unseen","P436 görülmemiş kök"),("joint","Her iki geçmiş dışında"),
            ("opportunity","Hedef yazımı uygun"),("fresh_opportunity","Yazımı uygun yeni kök"),
            ("reserved","Ayrı eski kontroller")]
    for k,label in labels:
        r=g(k)
        lines.append(f"| {label} | {r['n']} | {r['roots'].get('n',0)} | {r['soft']} | {r['supported']} | "
                     f"{r['aligned']} | {r['roots'].get('aligned',0)} | {r['added_hit']} | {r['rival']} | {r['uncovered']} |")
    lines+=["","Satırlar örtüşebilir. Tam eşleşme, kök ve türle birlikte kalan olayların ve son türün hedefle aynı olmasını gerektirir. "
            "Yeni eşleşme, ham adaylarda ve aynı kanıtla P506 kesmelerinde zaten bulunanları çıkarır.","",
            f"P436 iç öneri kayıtlarında daha önce görülmemiş {unseen['roots'].get('n',0)} kökün "
            f"{unseen['roots'].get('supported',0)} tanesi destekli sınıra ulaştı. "
            f"İnceleme geçmişindeki {result['history_size']} kökün dışındaki örneklerde "
            f"{fresh['missing_shape']} konumda yalnız biçim uyuşuyor. Eksik sözlük kanıtı başarı veya hata sayılmadı.","",
            "## Kanıt kaynakları","",
            "| Kaynak | Destek | Tam eşleşme | Yeni eşleşme | Yeni rakip | Doğru öneride yeni rakip |",
            "|---|---:|---:|---:|---:|---:|"]
    for name,prefix in [("P507 yerel TDK","tdk"),("Ek karşılaştırma, P21 adları","p21"),
                        ("İki ucu da yeni","new_pair")]:
        lines.append("| "+name+" | "+" | ".join(str(main[prefix+"_"+k]) for k in
            ("supported","aligned","added_hit","rival"))+f" | {correct[prefix+'_rival']} |")
    lines+=["",f"TDK kesitinde {sources['queries']} sorgu ve {sources['typed']} tür kaydı var. "
            f"Yalnız sorgu dışı biçimlerde {sources['p21']} ayrı P21 adı ek karşılaştırmaya açık. "
            "Üçüncü satır iki kaynağın alt kümesidir.",
            f" Ana grupta {main['missing']} konumda en az bir kanıtsız sınır var. "
            f"Bunların {main['unqueried']} tanesi TDK sorgusu dışında. Özel ad engeli {main['blocked']} konumda görüldü.","",
            "## Kapsam ve denetim","",
            f"{t['tokens']} TRAIN konumundan {t['comparable']} tanesi karşılaştırılabilir. "
            f"{t['excluded']} konum ayrıldı. Kalanların {t['reserve']} tanesi eski kontrol grubunda. "
            f"P507 adresleri ayrıca {t['addresses']}/91 doğrulandı.","",
            "| Ayrılma nedeni | Karşılaştırılabilir | Kayıtlı doğru |","|---|---:|---:|"]
    for k,label in (("P507","P507"),("ortak_cümle","Aynı cümle"),("ortak_pencere","Aynı yerel bağlam"),
                    ("çapraz","İç bölüm çakışması"),("tekrar","Diğer tekrarlar")):
        lines.append(f"| {label} | {result['drops'].get(k,0)} | {result['drop_correct'].get(k,0)} |")
    lines+=["",f"Kaynak dökümüne bağlanamayan geçmiş adres sayısı {result['history_unmatched']}. "
            "Yeni kök tanımı kayıtlı geçmişle sınırlıdır. P436 ölçütü yalnız iç önerilerde hesaplanır.",
            "",f"{len(result['checks'])} denetim geçti. Ajan taslağı ve iç geliştirme ölçümü. "
            "P21 adayları ve seçimler sabit. A3 yeniden puanlanmadı. Eğitim, kalibrasyon, çevrim içi sorgu ve kapalı TEST kullanımı yok.",
            "","[Konumlar](konumlar.tsv) · [Kökler](kokler.tsv) · [Doğru öneriye rakipler](rakipler.tsv) · "
            "[Ayrılanlar](disarida.tsv) · [Sayaçlar](result.json) · [Kontroller](kontroller.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
