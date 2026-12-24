"""Write Turkish reports with explicit denominators, also for empty groups."""
from collections import Counter
from .audit import EXCLUSIONS, SUPPORT
from .material import path_parts

HEADER = ["| Grup | Konum | Biçim | Belge | A1 kapsama | Tek adayla uyum | A3 çok adaylı uyum | Tam yol uyumu |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]


def percent(value):
    return "—" if value is None else f"%{100*value:.2f}".replace(".",",")


def table_row(name,g):
    return (f"| {name} | {g['rows']} | {g['forms']} | {g['docs']} | {g['reachable']} {percent(g['coverage'])} "
            f"| {g['single']} | {g['multi_ok']}/{g['multi']} {percent(g['A3_multi'])} | "
            f"{g['correct']} {percent(g['exact'])} |")


def render(result):
    archive = result["archive"]
    new = result["new"]
    g = new["main"]
    N = g["rows"]
    lines = ["# P259 · İç eğitimde görülmeyen sözcük biçimleri", "",
             f"{N} yeni biçim geçişinde {g['forms']} farklı yazılış, {g['roots']} kök ve tür çifti, "
             f"{g['docs']} belge var. A1 kaynak yolunu {g['reachable']} konumda üretti. "
             f"Bu konumların {g['single']} tanesinde tek aday vardı. "
             f"Çok adaylı {g['multi']} konumun {g['multi_ok']} tanesinde A3 kaynak yolunu seçti.", "",
             "## Doğrudan hizalanan ve çözümlenebilir kaynak sözcükleri", "", *HEADER,
             table_row("Yeni biçim",g),table_row("Görülmüş biçim",result["seen"]["main"]),
             table_row("Toplam",result["primary"]), "",
             "A1 kapsama ve tam yol uyumunun paydası gruptaki bütün konumlardır. A3 sütunu, kaynak yolu "
             "mevcut ve birden fazla kanonik adayı olan konumları içerir. Boş bir payda çizgiyle gösterilir.", "",
             f"Yeni biçimlerde {g['absent']} kaynak yolu adaylar arasında yok. Bunların {g['empty_candidates']} "
             f"tanesinde hiç aday üretilmemiş. Kaynak yolu mevcutken {g['multi_error']} farklı seçim var. "
             f"Kayıtlı önerisi kodlanamayan {g['selected_unencodable']} konum ayrıca işaretlendi.", "",
             "## Yeni biçimlerde kök ve desen desteği", "", *HEADER]
    for key,name in SUPPORT.items():
        if key in new["by_support"]:
            lines.append(table_row(name,new["by_support"][key]))
    lines.extend(["", "Kök desteği aynı kök ve başlangıç türünü gerektirir. Desen başlangıç türü, "
                  "sıralı ek olayları ve son türden oluşur. Kök ve desen başka örneklerde görülmüşse fakat "
                  "bu tam yol yoksa ayrı destek sayılır. P21 doğal iç eğitim sıklıkları ve P17 yazılmış "
                  "eğitim hedefleri kullanıldı.", "",
                  f"Aynı kök yalnız başka türde {result['new_root_known_spelling']} konumda görülmüş. "
                  f"Kök yazılışı için hiç etiketli destek bulunmayan {result['new_lemma_unseen']} konum var. "
                  "Eğitim kayıtlarında desteğin olmaması sabit sözlükte yokluk kanıtı vermez.", "",
                  "## Kök türü değiştiği halde son türün aynı kaldığı durumlar", "", *HEADER,
                  table_row("Aynı kök yazılışıyla rakip tür var",result["competition"]),
                  table_row("Seçim bu rakibe kaymış", result["same_final_root_change"]), "",
                  "İkinci satır yalnız uyuşmazlıkları sayar. İlk satırda başka hata tipleri de bulunabilir. "
                  f"Aday envanteri arşivlenmemiş çok adaylı konum sayısı {result['unknown_inventory']}.", "",
                  "| Kaynak kök türü → öneri / son tür | Konum |","|---|---:|"])
    for pair,n in sorted(result["root_changes"].items(),key=lambda item:(-item[1],item[0])):
        lines.append(f"| {pair} | {n} |")
    if not result["root_changes"]:
        lines.append("| Kayıt yok | 0 |")
    lines.extend(["", "[Kök türü örnekleri](KOKLER.md)", "", "## Tekrarların etkisi", "",
                  "| Yeni biçim grubu | A1 kapsama | A3 çok adaylı uyum | Tam yol uyumu |",
                  "|---|---:|---:|---:|",
                  f"| Konum başına | {percent(g['coverage'])} | {percent(g['A3_multi'])} | {percent(g['exact'])} |"])
    for code,name in (("by_form","Yazılış"),("by_root","Kök ve tür çifti"),("by_document","Belge")):
        values = new[code]
        fields = [percent(values[m]["mean"]) + f" ({values[m]['groups']})" for m in ("coverage","A3_multi","exact")]
        lines.append(f"| {name} başına | " + " | ".join(fields) + " |")
    lines.extend(["","Önce her grubun oranı hesaplandı, sonra bu oranların basit ortalaması alındı. "
                  "Parantezler tanımlı paydası olan grup sayısını gösterir.", "",
                  f"Aynı cümle ve karakter aralığında {new['duplicates']} ek tekrar var. "
                  f"Çelişkili referans taşıyan {new['conflicting_locations']} konum yalnız alttaki tekilleştirmeden çıkarıldı.",
                  "", *HEADER, table_row("Tekil, tutarlı bağlamlar",new["distinct_consistent"]), "",
                  "## Kapsam denetimi", "",
                  f"{archive['natural_docs']} doğal eğitim belgesi, {archive['authored']} yazılmış eğitim kaydı ve "
                  f"{archive['held_docs']} ayrılmış belge kullanıldı. Kaynakta {archive['counts']['source_words']} "
                  f"sözcük, birim arşivinde {result['total_units']} konum var. Bir sözcük birden çok birime "
                  "ayrılabildiği için bu iki kapsam toplanmaz.", "",
                  "| Kaynak sözcüğün durumu | Sayı |","|---|---:|"])
    for name,n in archive["source_counts"].items():
        lines.append(f"| {name} | {n} |")
    lines.extend(["","| Dışarıda tutulan birimler | Sayı |","|---|---:|"])
    for k,name in EXCLUSIONS.items():
        lines.append(f"| {name} | {result['excluded'].get(k,0)} |")
    lines.extend(["", "Noktalama ayrıldıktan sonra eşleştirilen sözcüklerde hizalama aday kanıtına dayandığı "
                  "için bu grup ana paydadan ayrı tutuldu.", "", *HEADER,
                  table_row("Yansıtılmış, yeni",result["projected_new"]),
                  table_row("Yansıtılmış, görülmüş",result["projected_seen"]), "",
                  f"P258’deki {result['anchors']['targets']} hedef ve sağ komşuları arşivle eşleştirildi. "
                  f"Önceki 15 örnekten yeni kapsamın dışında kalanların numaraları "
                  f"{result['anchors']['outside_new_scope'] or 'yok'}.", "",
                  "Bu rapor P21 iç A3 önerilerinden üretildi. A2 kabulü veya bağımsız TEST başarısı ölçülmedi. "
                  "Üretim modeli, etiketler, kurallar ve sözlük değiştirilmedi."])
    return "\n".join(lines)+"\n"


def describe(key):
    root,pos,events,final = path_parts(key)
    return " → ".join([f"{root} ({pos})",*(tag for tag,_ in events),final])


def examples(rows):
    choices = [r for r in rows if not r["seen"] and r["source_alignment"]=="EXACT_WORD" and
               r["eligible"] and r["difference"]=="root_pos_same_end"]
    lines = ["# P259 · Aynı kök yazılışı, farklı kök türü, aynı son tür","",
             f"{len(choices)} konum bulundu. Kaynak yolu ile A3 önerisi birlikte gösteriliyor. "
             "Kayıtlar otomatik eğitim etiketine çevrilmedi.", ""]
    for row in sorted(choices,key=lambda r:(r["root"],r["id"],r["unit"])):
        i,j,text = row["start"],row["end"],row["text"]
        lines.extend([f"## {row['raw']} · {row['id']} · birim {row['unit']}", "",
                      "> " + text[:i]+"**"+text[i:j]+"**"+text[j:], "",
                      "- Kaynak · " + describe(row["gold_key"]), "- İç A3 · " + describe(row["selected_key"]),
                      f"- Aday sayısı · {row['candidate_count']}", ""])
    return "\n".join(lines)+"\n"
