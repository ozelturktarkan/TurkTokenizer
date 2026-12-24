"""İki kolun yararını ve eski kararlardaki değişimi ayrı göster."""
from .hazirla import PROTECT
from .kural import ARMS

LABELS = dict(correct="P583 doğru kabulleri",blocks="Yanlış kabulden BPE'ye dönüşler",
              history="Tarihsel panel eşleşmeleri",prior91="P571 sonrasındaki kazanımlar",
              last12="P583 kazanımları",spared15="P583 ile önlenen kayıplar",
              comparison="Üç veya daha çok lider",locked="Bitişik “şimdi” tekrarı",
              shared="Aynı kimlik dizisi veren “düzenli”",behind="Sıralamada geride",
              same2="Önceki ortak fiziksel diziler",prior="Önceki diğer yanlışlar",
              gaps="A1'de doğru aday yok",repeats="“Sık sık” kontrolleri")
NAMES = {"dar":"Dar","genis":"Geniş"}


def number(n):
    return f"{n:,}".replace(",",".")


def report(summary,groups,audit):
    lines = ["# P584 · İlk sırayı paylaşan iki aday","",
             "P583 bağlam kolunda 22.112 doğru kabul ve 297 yanlış kabul vardı. "
             "Aşağıdaki değişimler aynı 28.450 DEV ve P225 konumuna aittir.",
             "", "| Kol | Hedef kazanımı | 49 farklı yolda kazanım | Toplam kazanım | Kayıp | Doğru kabul | Yanlış kabul |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {NAMES[k]} | {v['target_gains']}/52 | {v['eligible_gains']}/49 | {v['gains']} | "
                     f"{v['losses']} | {number(t['correct'])} | {number(t['wrong'])} |")
    lines += ["","Her iki kolda 4.634 BPE dönüşü, 1.297 etiketi belirsiz ve 110 bölünmüş konum var.",
              "", "## Değişimlerin kapsamı","",
              "| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı değişim | Tüm korumalar ve kapsam |",
              "|---|---:|---:|---:|---:|---:|---|"]
    for k in ARMS:
        v = summary[k]
        dev,web = (v["panels"][p] for p in ("DEV","P225"))
        status = "Korundu" if v["preservation"] else "İncele"
        lines.append(f"| {NAMES[k]} | {dev['gains']} / {dev['losses']} | {web['gains']} / {web['losses']} | "
                     f"{v['other_wrong']} | {v['other']} | {v['outside']} | {status} |")
    lines += ["","Hedef dışı değişim sütunu diğer sütunlarla kesişebilir. "
              "Bir kolda hiç kayıp olmasa bile farklı bir yanlışa geçiş, diğer değişimler veya hedef dışı bir değişim inceleme gerektirir.",
              "","## 50 cümlede 52 konum","",
              "18 DEV ve 34 P225 konumunda kaynak adayı ile P583 seçimi arasındaki ilk fark ölçüldü. "
              "İki “şimdi” ikileme kontrolüdür. “Düzenli”de kaynak ile taban aynı fiziksel diziyi kullanır. "
              "“Baskın”, “indirdiğin” ve “düzenli” için taban seçimi iki liderin dışındadır.",
              "","| İlk fark | Kol | Konum | Farklı yol ve açık seçim | Kazanım | Farklı yanlış | Değişmedi |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for g in groups:
        lines.append(f"| {g['group']} | {NAMES[g['arm']]} | {g['total']} | {g['eligible']} | "
                     f"{g['gains']} | {g['other_wrong']} | {g['held']} |")
    lines += ["","## Durumu, seçimi ve kimlik dizisi korunan konumlar","",
              "| Grup | Başlangıç | Dar | Geniş |","|---|---:|---:|---:|"]
    for key,n in PROTECT.items():
        a,b = (summary[k]["kept"][key] for k in ARMS)
        lines.append(f"| {LABELS[key]} | {number(n)} | {number(a)} | {number(b)} |")
    lines += ["","Koruma grupları kesişir. Tarihsel 489 eşleşme 484 doğru kabul ve beş BPE dönüşünü kapsar.",
              "","## Yöntem ve sınırlar","",
              f"İki lideri olan {number(audit['aligned_ties'])} konumda aynı kurallar kullanıldı. "
              "Dar kol, tek adayın güçlü destek aldığı ve diğer adayla tabanın hiç destek almadığı durumda öneri verir. "
              "Geniş kol, iki liderden biri diğerini ve tabanı geçtiğinde daha zayıf ipuçlarını da kullanır. "
              "Her öneride farklı ve tek bir fiziksel yol gerekir.",
              "","Kararlar kapatıldıktan sonra kaynak etiketleri açıldı. Bu veriler kural geliştirme ve regresyon denetiminde kullanıldı. "
              "Bağımsız başarı ölçümü yapılmadı. Eğitim, kalibrasyon ve yayın değişikliği yok.",
              "","Aday gerekçeleri adaylar_104.tsv, iki kolun değişimleri degisimler.tsv, kayıpları kayiplar.tsv dosyasında bulunur."]
    return "\n".join(lines)+"\n"
