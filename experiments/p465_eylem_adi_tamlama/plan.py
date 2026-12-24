"""P464 tablosundaki bekleyen dalları P416 kuralları ve aile kartlarıyla eşleştir."""
import csv
from .hazirla import HERE, PREV, P416, require, read
from .dosya import save, atomic

PACKETS = (
    ("Arayüzde ad sınırı ve komut", "K07.1 K07.2 K07.3 K07.4",
     "Etiket ve araç adının sınırı, sağdaki hâl ve yönetici yüklem.",
     "Tıklanan etiket ile doğrudan emri, ilgi yönü ile bulunma görevini ayır. P406–P412 ve P453–P454 kayıtlarıyla başla."),
    ("Kişi, konuşan ve sahip", "K05.5 K09.1 K09.2 K09.5",
     "Özne, açık tamlayan, kişi ve kip ekleri.",
     "Ben ve benim ile sen ve senin karşıtlığını koru. Örtük sahibi açık zamirle aynı güven düzeyinde puanlama."),
    ("Zaman bağı ve ad öbeği", "K12.1 K12.2 K14.1 K14.2",
     "Yakındaki yüklem, eylem çerçevesi ve ad başı.",
     "Ad ve sıfat köklerini, sıralı eylemi ve ölçülen adı ayrı sınayarak P340 ile P357–P359 kayıtlarını kontrol et."),
    ("Ayrılma, zaman ve koşul", "K13.1 K13.2 K13.3 K13.4",
     "Önce kapsamı, ayrılma tümleci ve yan cümlenin yüklemi.",
     "P413 kayıtlarında zaman, yapılmayan iş ve ön koşulu birbirine aktarma. K13.5 için çapraz kontrol ayır."),
    ("Koşul ve birleşik yüklem", "K09.3 K10.1 K10.2 K13.5",
     "Yan cümle, mastar, yardımcı fiil ve olumsuzluk kapsamı.",
     "Koşul, zorunluluk ve kaçınılmazlık anlamını ayrı ölç. K10.1 yalnız ilişki bildirir."),
    ("Derece, karşılaştırma ve kapsam", "K01.2 K01.3 K15.4 K18.3",
     "Niteleyicinin başı, karşılaştırılan ögeler ve eşgüdüm sınırı.",
     "K01.3 ile K18.3 yalnız ilişkidir. Eşitlik ekini tarz zarfından, iki yerel dereceyi ortak kapsamdan ayır."),
    ("Yüklem ve niteleme", "K16.1 K16.3 K16.4 K15.1",
     "Bağımsız yüklem, adlaşmış yan cümle ve nitelenen baş.",
     "K16.2 önceki kontrol olarak kalsın. Yoksunluk anlamını yalnız sıfat türünden çıkarma."),
    ("Geçmiş olay ve çatı", "K09.4 K17.1 K17.2 K17.3",
     "Yerel yüklem, eyleyici ve etkilenen katılımcı.",
     "Geçmiş zaman tek başına çatı kanıtı vermez. Ettirgen, edilgen ve dönüşlü adayların varlığını ayrı ölç."),
    ("Gönderge ve parça ilişkisi", "K02.1 K02.2 K06.1 K06.2",
     "Metin içi gönderge, öbek sınırı ve nesneyi yöneten fiil.",
     "Kişi ve tür adını, bütünün parçası ile ayrı nesneyi iki alt grupta incele. Belge dışından gönderge taşıma."),
)


def prepare(started):
    with (PREV/"dallar.tsv").open(encoding="utf-8-sig", newline="") as f:
        rows = {r["Dal"]:r for r in csv.DictReader(f, delimiter="\t")}
    rules = {r["id"]+"."+str(i):b for r in read(P416/"kurallar.json")["rules"]
             if r["id"].startswith("K") for i,b in enumerate(r["branches"],1)}
    families = {r["id"]:r for r in read(P416/"aileler.json")["rows"]}
    pending = {k for k,v in rows.items() if v["P464 sonu"] in
               ("Çözülmemiş","Anlam veya gönderge gerekiyor")}
    require(len(rows)==62 and rows.keys()==rules.keys() and len(pending)==36, "P464 dalları")
    text = ["# P465 sonrası · 36 dal için dokuz çalışma paketi", "",
            "P465’in 36 karşılaştırma konumu bu 36 daldan ayrı sayılır. Bu plan deney başlatmaz. "
            "P466 ve sonraki numaralar öneridir. Her koşunun ardından bekleyen dalları güncelle.", "",
            "| Öneri | Ortak inceleme | Dallar |", "|---|---|---|"]
    seen, groups, details = set(), [], []
    for i,(title,codes,basis,limit) in enumerate(PACKETS,466):
        stage = "P"+str(i)
        items = []
        text.append(f"| {stage} | {title} | {codes.replace(' ', ' · ')} |")
        details += ["", f"## {stage} · {title}", "", basis+" "+limit, ""]
        for code in codes.split():
            require(code in pending and code not in seen, code)
            seen.add(code)
            row, rule = rows[code], rules[code]
            fam = families[code.split(".")[0]]
            require(row["Okuma"]==rule["interpretation"], code)
            items.append(dict(branch=code, reading=row["Okuma"], signals=rule["requires"],
                              relation_only=not rule["match"], syntax=row["Sözdizimi"],
                              semantics=row["Anlam ve gönderge"], check=row["Kalan inceleme"],
                              family_cards=fam["primary"], status="planned"))
            details.append(f"- **{code} · {row['Okuma']}** — {row['Kalan inceleme']}")
        require(len(items)==4, stage)
        groups.append(dict(proposed=stage, title=title, shared=basis, safeguards=limit, items=items))
    require(seen==pending and len(groups)==9, "Paket kapsamı")
    text += ["", "## Ortak ölçüm", "",
             "Her pakette adayları bir kez oku. Her dalın hedefini, olumlu örneğini, karşı örneğini ve beklenen işaretlerini önceden kaydet. "
             "Tek bir örneğin dört dalı birden doğruladığını varsayma. Aynı konumun tekrarını ayrıca bildir.", "",
             "Her dal için ayrı ayrı aday varlığı, öneri, doğru bağ, yanlış bağ, erteleme ve önceki kontrollerde kayıp say. "
             "İlişki dallarında aday seçimi puanlama. Yalnız tasarlanmış örnek varsa bunu ayrıca belirt. "
             "Anlam veya gönderge kanıtı eksikse ilgili dal açık kalır. Bir dalın örnek eksiği diğer üç dalın sonucunu engellemez.", "",
             "P416 aile kartları aday arama havuzudur. Dal hedefi başına konum sayısı değildir. Üç yazım ve 52 eski aday eksikliği ayrı kalır. "
             "P438 ölçütlerini uygula. Eğitim veya kapalı TEST bu planın parçası değildir.",
             "", "[Makinece okunabilir plan](dortlu_plan.json) · [Önceki 62 dal](../p464_eylem_adi_yerel_bag/dallar.tsv)"] + details
    obj = dict(phase="P465", baseline="P464", pending=len(pending), groups=groups, experiment_started=False)
    md = "\n".join(text)+"\n"
    if started:
        require(read(HERE/"dortlu_plan.json")==obj and
                (HERE/"DORTLU-PLAN.md").read_text(encoding="utf8")==md, "Paket planı")
    else:
        save(HERE/"dortlu_plan.json", obj)
        atomic(HERE/"DORTLU-PLAN.md", md)
