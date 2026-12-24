"""Sonuçları koşu kayıtlarından yaz."""
from .hazirla import table


def render(out,result):
    groups=result["groups"]
    usage=result["inventory"]
    def n(v):
        return f"{v:,}".replace(",",".")
    def f(v):
        return f"{float(v):+.5f}".replace(".",",")
    def field(v):
        return str(v).replace("|","&#124;").replace("\n"," ")
    main=groups["assessment"]
    focus=groups["odak"]
    lead=groups["assessment/odak"]
    rows=["# P544 · Ortak ağırlıklar ve ek sütunlar","",
          "P543’ün 20.927 kayıtlı A ve B seçimi ile referans kayıpları yeniden doğrulandı. "
          "Yeni eğitim, A2 kalibrasyonu ve model seçimi yapılmadı.","",
          f"**Ana değerlendirmede** 7.053 konumun {main['AB']['changed']} tanesinde A ve B ayrıştı. "
          f"A’dan yalnız ortak B ağırlıklarına geçince net {main['AC']['net']:+d}, ek sütunlar açılınca "
          f"net {main['CB']['net']:+d} eşleşme değişimi oldu. "
          f"105 işaretli konumda ek sütunlar {lead['CB']['changed']} seçimi değiştirdi.","",
          f"Üç iç roldeki **307 işaretli konumda** B’nin ek sütunları {focus['CB']['gain']} kazanım ve "
          f"{focus['CB']['lost']} kayıp getirdi. {focus['CB']['changed_wrong']} değişimde iki yol da kaynakla uyuşmadı. "
          f"A ve B aynı kararı verdiği hâlde ara adımda değişen {groups['dengelenen']['AB']['n']} konum var.","",
          "A eski ortak ağırlıkları, C yalnız B’nin ortak ağırlıklarını, B kendi ortak ve ek ağırlıklarını kullanır. "
          "D yalnız tanı için A’nın ortak ağırlıklarına B’nin ek sütunlarını ekler. "
          "A → C ortak ağırlık değişimini, C → B puanlama sırasında ek sütunların etkisini gösterir. "
          "A → D aynı ek sütunların A üzerinde etkisini kontrol eder.","",
          "| Grup | Konum | A doğru | C doğru | B doğru | D doğru | A → C kazanç / kayıp | C → B kazanç / kayıp | A → D kazanç / kayıp |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for label,key in (("İç değerlendirme","assessment"),("İç değerlendirme, işaretli","assessment/odak"),
                      ("A2 için ayrılan","fit"),("Eşik için ayrılan","threshold"),
                      ("Üç rol birlikte","tümü"),("İşaretli","odak"),("-madan / -meden","madan_bicimi"),
                      ("-ca / -ce / -ça / -çe","ca_bicimi"),("İşaretsiz","işaretsiz"),
                      ("21 değişim","değişen"),("83 eski kayıp","eski kayıp"),("17 eski kazanım","eski kazanım")):
        g=groups[key]
        cells=[label,n(g["AB"]["n"]),n(g["AB"]["before"]),n(g["AC"]["after"]),n(g["AB"]["after"]),
               n(g["AD"]["after"])]+[f"{g[k]['gain']} / {g[k]['lost']}" for k in ("AC","CB","AD")]
        rows.append("| "+" | ".join(cells)+" |")
    rows+=["","Toplamlar iç içe geçer. Üç rol birlikte yalnız tanı amaçlıdır. 21 değişimin üçü 307 konumun içinde. "
           "İşaretsiz 18 değişimde B’nin ek sütunları puana girmedi.","",
           f"20.672 ek sütunun {n(usage['active'])} tanesi en az bir adayda kullanıldı. "
           f"{n(usage['varying'])} sütun en az bir konumda adayların yalnız bir kısmında görüldü. "
           f"{usage['positions_with_column']} işaretli konumda en az bir eğitim sütunu bulundu. "
           "Bir sütunun görünmesi tek başına kararın değişmesini gerektirmez.","",
           "## Değişen 21 karar","",
           "Puan farkı, B’nin seçtiği adayın puanından A’nın seçtiği adayın puanı çıkarılarak hesaplandı. "
           "Pozitif katkı B’nin seçtiği adayı destekler. Adım, birinci sıranın değiştiği yeri gösterir. "
           "İki adımda değişim varsa C üçüncü bir aday seçmiştir.","",
           "| Sözcük | Konum | Sonuç | Karar değişimi | Ortak katkı | Ek katkı | Yapı | Sol | Sağ |",
           "|---|---|---|---|---:|---:|---:|---:|---:|"]
    for row in table(out/"degisen_21.tsv"):
        cells=[field(row["raw"]),row["address"],"kazanım" if row["transition"]=="gain" else "kayıp",
               row["step"]]+[f(row[k]) for k in ("common_change","extra_change","local","left","right")]
        rows.append("| "+" | ".join(cells)+" |")
    rows+=["","A ve B birlikte eğitilmedi. Her ikisi aynı veride ayrı ayrı öğrenildi. "
           "Bu ayrım ek sütunların sabit ağırlıklarla puana katkısını ölçer. "
           "Ortak ağırlıkların eğitim sırasında neden değiştiğini tek başına belirlemez. "
           "İç veri, bağımsız başarı ve BPE üstünlüğü iddiası sağlamaz.","",
           " · ".join(f"[{label}]({name})" for label,name in (
            ("21 değişim","degisen_21.tsv"),("307 konum","odak_307.tsv"),("100 kontrol","kontrol_100.tsv"),
            ("20.672 sütun","ozellik_20672.tsv"),("Grup ölçüleri","gruplar.tsv"),("Sonuç verisi","result.json"),
            ("Makbuz","receipt.json")))]
    return "\n".join(rows)+"\n"
