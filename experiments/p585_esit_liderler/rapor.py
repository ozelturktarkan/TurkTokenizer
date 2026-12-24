"""İki kolun yararını ve eski kararlardaki değişimi ayrı göster."""
from .hazirla import PROTECT
from .kural import ARMS

LABELS = dict(correct="P584 doğru kabulleri",blocks="Yanlış kabulden BPE'ye dönüşler",
              history="Tarihsel panel eşleşmeleri",prior121="P571 sonrasındaki kazanımlar",
              last30="P584 kazanımları",extra15="P584 geniş kolundaki ek kazanımlar",
              multiple="Birden çok fiziksel yol",source_review="P584 kaynak incelemesi (marka)",
              locked="Bitişik “şimdi” tekrarı",
              shared="Tabanla aynı kimlik dizisi",behind="Sıralamada geride",
              same2="Önceki ortak fiziksel diziler",prior="Önceki diğer yanlışlar",
              gaps="A1'de doğru aday yok",repeats="“Sık sık” kontrolleri")
NAMES = {"dar":"Dar","genis":"Geniş"}


def number(n):
    return f"{n:,}".replace(",",".")


def report(summary,groups,audit):
    lines = ["# P585 · İki ve daha çok adayın ilk sırayı paylaştığı konumlar","",
             "P584 geniş kolunda 22.142 doğru kabul ve 267 yanlış kabul vardı. "
             "Aşağıdaki değişimler aynı 28.450 DEV ve P225 konumuna aittir.",
             "", "| Kol | İkili | Çoklu | Hedefte kazanım | 107 farklı yolda kazanım | Toplam kazanım | Kayıp | Doğru kabul | Yanlış kabul |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {NAMES[k]} | {v['cohorts']['ikili']}/22 | {v['cohorts']['çoklu']}/92 | {v['target_gains']}/114 | {v['eligible_gains']}/107 | {v['gains']} | "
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
              "","## 109 cümlede 114 konum","",
              "48 DEV ve 66 P225 konumunda kaynakla P584 arasındaki ilk fark izlendi. "
              "İki ikileme konumu, tabanla aynı diziyi veren iki kaynak ve birden çok fiziksel yolu olan üç kaynak ayrı değerlendirildi. "
              "Diğer 107 kayıtta farklı bir tekil yol olması kazanım garantisi vermez.",
              "",f"Kaynak denetimi için {audit['source_review']} hedef işaretlendi. Bu kayıtların adayları ve gerekçeleri "
              "kaynak_inceleme.tsv dosyasında. Etiketler ve puanlama değiştirilmedi.",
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
              f"İlk sırada eşitlik bulunan {number(audit['aligned_ties'])} konumda aynı kurallar kullanıldı. "
              "Dar kol, tek adayın güçlü destek aldığı ve diğer adaylarla tabanın hiç destek almadığı durumda öneri verir. "
              "Geniş kol, bir aday tüm rakiplerini ve tabanı geçtiğinde daha zayıf ipuçlarını da kullanır. "
              "Her öneride tabandan farklı ve tek bir fiziksel yol gerekir. Yeni yolu bir başka lider de kullanıyorsa yalnız geniş kol öneri verebilir.",
              "","Kararlar kapatıldıktan sonra kaynak etiketleri açıldı. Bu veriler kural geliştirme ve regresyon denetiminde kullanıldı. "
              "Bağımsız başarı ölçümü yapılmadı. Eğitim, kalibrasyon ve yayın değişikliği yok.",
              "","Aday gerekçeleri adaylar_687.tsv, iki kolun değişimleri degisimler.tsv, kayıpları kayiplar.tsv dosyasında bulunur."]
    return "\n".join(lines)+"\n"
