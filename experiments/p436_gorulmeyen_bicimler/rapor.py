"""Kayıtlı P21 iç önerileri üzerinden geliştirme dökümü."""
def fmt(n):
    return f"{n:,}".replace(",",".")


def report(s):
    g = s["groups"]
    new = g["new"]
    c = new["choice"]
    lines = ["# P436 · İç öğrenmede görülmeyen biçimler","",
        f"Önceden puanlanan {fmt(g['all']['n'])} iç geliştirme sözcüğünün **{fmt(new['n'])}** tanesinin "
        "Türkçe küçük harfli yüzeyi doğal öğrenme kayıtlarında ve ek öğretim örneklerinde geçmedi. "
        f"Bunların {fmt(new['valid'])} tanesi P435 ölçütlerine göre karşılaştırılabiliyor. "
        f"Bu alt kümede {fmt(new['forms'])} farklı yüzey var.","",
        f"Karşılaştırılabilir yeni biçimlerde {fmt(new['present'])} referans yolu P21 adaylarında bulundu. "
        f"İç seçici {fmt(c.get('match',0))} defa bu yolu, {fmt(c.get('different',0))} defa başka bir yolu önerdi. "
        f"{fmt(c.get('absent',0))} referans yolu adaylarda yoktu.","",
        "## Yüzey ve kök ayrımı","",
        "Her satırda yalnız karşılaştırılabilir konumlar sayılır. Kök eşleşmesi önerilen yolun kök yazımını, "
        "tam eşleşme türler ve olaylar dahil tüm anahtarı karşılaştırır.","",
        "| Kesit | Konum | Yol mevcut | Yol eksik | Kök eşleşti | Tam eşleşti | Farklı öneri |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    header = lines[-2:]
    def row(k,label):
        a=g[k]
        vals=[a["valid"],a["present"],a["choice"].get("absent",0),a["matched_roots"],
              a["choice"].get("match",0),a["choice"].get("different",0)]
        return "| "+label+" | "+" | ".join(map(fmt,vals))+" |"
    for k,name in [("all","Tüm iç geliştirme"),("seen","Görülmüş yüzey"),("new","Yeni yüzey")]:
        lines.append(row(k,name))
    lines.extend(["","### Yeni yüzeylerin birbirini dışlayan beş grubu","",*header])
    for k,name in [("known_path","Aynı yol görülmüş"),("known_pattern","Kök ve tür tanıdık, yol yeni, desen tanıdık"),
                   ("new_pattern","Kök ve tür tanıdık, desen yeni"),("new_pos","Kök tanıdık, tür yeni"),
                   ("new_root","Kök iç referansta yok")]:
        lines.append(row(k,name))
    lines.extend(["","### Yeni yüzey ve iç referansta olmayan kök","",*header])
    for k,name in [("root_typed","P21 sözlüğünde kök ve tür var"),("root_other_pos","Kök başka türde var"),
                   ("root_missing","Sözlükte aynı kök yok")]:
        lines.append(row(k,name))
    lines.extend(["","### Ayrı denetimler","",*header])
    for k,name in [("no_overlap","Öğrenme ile küçük harfli içerik çakışması olmayan yeni yüzey"),
                   ("non_proper","Yeni yüzey, özel ad dışı"),
                   ("new_pool_root","Yeni yüzey, kök gözetimli adaylarda da yok"),
                   ("new_pool_root_typed","Bunlardan sözlükte kökü ve türü olanlar"),
                   ("typed_new_root_pattern","İç referansta yeni kök, sözlükte aynı tür ve bilinen desen"),
                   ("typed_new_root_new_pattern","İç referansta yeni kök, sözlükte aynı tür ve yeni desen"),
                   ("role_fit","fit grubunda yeni yüzey"),("role_threshold","threshold grubunda yeni yüzey"),
                   ("role_assessment","assessment grubunda yeni yüzey")]:
        lines.append(row(k,name))
    lines.extend(["","Bu son kesitler örtüşebilir. Sözlük karşılaştırması P21’in kayıtlı madde başı ve türüne bakar. "
        "Bir kökün iç referansta bulunmaması, sözlükte de bulunmadığı anlamına gelmez.","",
        "## Kapsam ve sınırlar","",
        f"İç öğrenme için {fmt(s['totals']['supervised'])} doğal sıralayıcı örneği ve "
        f"{fmt(s['totals']['authored'])} ek örnek kontrol edildi. P21’in dışladığı "
        f"{fmt(s['totals']['excluded'])} kaynak sözcüğü iki gruba da alınmadı. "
        f"{len(s['overlap_counts'])} rol çiftinde belge, içerik ve eski ham imza kesişimi boş. "
        f"{new['n']-g['no_overlap']['n']} yeni yüzey konumunda ek küçük harfli içerik örtüşmesi bulundu.","",
        f"{len(s['checks'])} yapısal sınama geçti. Veriler daha önce geliştirmede kullanıldı. "
        "Rakamlar bağımsız genelleme sonucu veya A2 kabulü sayılmaz. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
        "[Sayımlar](result.json) · [Tablo](inceleme.tsv) · [Konumlar](bicimler.jsonl.gz) · "
        "[Bölüm denetimi](bolumler.json) · [Kontroller](kontroller.json) · [Kaynaklar](karsilastirma.json) · "
        "[Makbuz](receipt.json)",""])
    return "\n".join(lines)
