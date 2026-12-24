"""Hedefteki değişimler, fiziksel erişim ve eski seçimlerin korunması."""
from .hazirla import PROTECT
from .kural import ARMS
from .olcum import LABELS

PROTECTION = dict(correct="P586 doğru kabulleri",blocks="Önlenen yanlış kabuller",
                  history="Tarihsel panel",last5="P586 düzeltmeleri",prior19="P585 kazanımları",
                  prior143="P571 yanlışlarından P586'da doğru olanlar",ne_correct="Doğru ne seçimleri",
                  ne_unknown="Belirsiz ne kayıtları",gaps="Kaynak adayı eksik",repeats="Sık sık kontrolleri")
PATHS = dict(distinct="Tek ve farklı dizi",shared="Tabanla ortak dizi",multiple="Birden çok dizi")
NAMES = dict(yerel="Yerel",ipucu="Ek ipucu")


def number(n):
    return f"{n:,}".replace(",",".")


def report(summary,groups,audit):
    lines = ["# P587 · Dört gruptaki 147 karar","",
             "P586 bağlam kolu 22.164 doğru, 245 yanlış kabul ve 4.634 BPE dönüşü verdi. "
             "Başlangıçtaki 245 yanlış kabulün 147'sinde kaynak adayı vardı. Diğer 98 konum A1 eksikleri olarak ayrıca izleniyor.",
             "", "| Kol | Hedefte kazanım | Yeni kayıp | Net | Doğru kabul | Yanlış kabul | Korumalar ve kapsam |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for k in ARMS:
        x = summary[k]
        t = x["totals"]
        status = "Korundu" if x["preservation"] else "İncele"
        lines.append(f"| {NAMES[k]} | {x['target_gains']}/147 | {x['losses']} | {x['gains']-x['losses']:+d} | "
                     f"{number(t['correct'])} | {number(t['wrong'])} | {status} |")
    lines += ["","## “Ne alaka”","",
              "P586 zamir seçti. P225 kaynağı zarf bekliyor. Bu konum geride kalan 44 adayın içinde.",""]
    for k in ARMS:
        z = summary[k]["ne_alaka"]
        state = "kaynakla eşleşti" if z["state"]=="correct" else "uyuşmazlık sürüyor"
        lines.append(f"- **{NAMES[k]}** kolunda {state}. Karar gerekçesi “{z['reason']}”.")
    for field,title,names in (("group","P586 kayıtlarındaki dört grup",LABELS),
                              ("physical","Kaynak adayının fiziksel yolu",PATHS)):
        lines += ["","## "+title,"","| Grup | Kol | Konum | Kazanım | Farklı yanlış | Değişmedi |",
                  "|---|---|---:|---:|---:|---:|"]
        for g in groups:
            if g["field"]==field:
                lines.append(f"| {names[g['group']]} | {NAMES[g['arm']]} | {g['total']} | "
                             f"{g['gains']} | {g['other_wrong']} | {g['held']} |")
    lines += ["","İki tablo aynı 147 konumu farklı açılardan sınıflandırır. İlk gruplamada iki eski ortak dizi kaydı var. "
              "Bütün gruplarda kaynak yolunu P586 ile karşılaştırınca 12 ortak dizi bulunuyor. Aynı kimlik dizisine geçen "
              "bir tür önerisi uygulanmaz. İlgili öneriler ortak_dizi_12.tsv içinde incelenebilir.",
              "", "## Değişimler ve denetim","",
              "| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Hizalanmayan değişim |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        x = summary[k]
        dev,web = (x["panels"][p] for p in ("DEV","P225"))
        lines.append(f"| {NAMES[k]} | {dev['gains']} / {dev['losses']} | {web['gains']} / {web['losses']} | "
                     f"{x['other_wrong']} | {x['other']} | {x['outside']} | {x['unaligned']} |")
    lines += ["","Hedef dışı değişimler diğer sütunlarla kesişebilir. 1.297 belirsiz konum ve 110 bölünmüş kaynak konumu var.",
              "","## Durumu, seçimi ve kimlik dizisi korunanlar","",
              "| Grup | Başlangıç | Yerel | Ek ipucu |","|---|---:|---:|---:|"]
    for key,n in PROTECT.items():
        a,b = (summary[k]["kept"][key] for k in ARMS)
        lines.append(f"| {PROTECTION[key]} | {number(n)} | {number(a)} | {number(b)} |")
    lines += ["","Listeler kesişir. 489 tarihsel eşleşme 484 doğru kabul ve beş BPE dönüşünü içerir.",
              "", "## Kapsam ve dosyalar","",
              f"{number(audit['accepted'])} kabul birimindeki 73.014 aday incelendi. Bunların "
              f"{number(audit['aligned'])} birimi kaynak konumlarıyla tam hizalandı. İki ayrı birim hizasiz_2.tsv dosyasındadır. "
              "Kararlar kapandıktan sonra 28.450 DEV ve P225 konumu ölçüldü.",
              "",f"949 hedef adayının puanları adaylar_949.tsv içinde. Kaynakla yeniden okunmak üzere "
              f"{audit['source_review']} konum kaynak_inceleme.tsv dosyasına alındı. Bu işaretler etiketleri veya puanlamayı değiştirmedi.",
              "", "Yerel kol kabul edilmiş komşularla güçlü ve tekil desteği arar. Ek ipucu kolu daha zayıf kanıtı ve "
              "BPE komşularının kayıtlı adaylarını da kullanır. İki kol arasındaki fark her iki değişikliği birlikte içerir. "
              "Kurallar geliştirmede görülen verilerle değerlendirildi. Bağımsız ölçüm, eğitim, kalibrasyon veya yayın değişikliği yapılmadı."]
    return "\n".join(lines)+"\n"
