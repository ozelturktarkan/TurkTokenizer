TITLES = {"natural_proper":"Doğal küçük harfli özel ad", "controlled_proper":"Yazımı dönüştürülmüş özel ad",
          "natural_common":"Doğal küçük harfli cins isim"}


def ratio(n, d):
    return f"{n}/{d} (%{100*n/d:.2f})" if d else "0/0 (örnek yok)"


def panel_table(totals):
    lines = ["| Panel | Konum | Eksik arama | Özgün girdide zaten var | Geri gelen doğru yol / eksik doğru yol | Sahte aday açılan / tamamlanan cins isim |",
             "|---|---:|---:|---:|---:|---:|"]
    for group, name in TITLES.items():
        c = totals[group]
        get = lambda key: c.get(key, 0)
        common = group == "natural_common"
        recovered = ratio(get("recovered"), get("recovered")+get("missed"))
        false_open = ratio(get("false_open"), get("rows")-get("incomplete"))
        lines.append(f"| {name} | {get('rows')} | {get('incomplete')} | "
                     f"{'—' if common else get('already_present')} | "
                     f"{'—' if common else recovered} | {false_open if common else '—'} |")
    return lines


def render(r):
    controlled = r["totals"]["controlled_proper"]
    common = r["totals"]["natural_common"]
    exact = controlled.get("physical_recovered", 0)
    anchor = r["diagnostic"]
    example_ids = [x["ids"] for x in anchor["variants"] if x["key"] == anchor["reference"]]
    shared = r["shared"]
    lines = ["# P207 · Küçük harfli, kesmesiz yazımda bilinen özel ad yolları", "",
             "Veri yerel trmor TRAIN arşividir. Sayım birimi kaynak sözcük konumudur. "
             "Yan adaylar yalnızca analizde denenir. Ham metin ile P185’in yayımladığı ID’ler korunur.", "",
             *panel_table(r["totals"]), "",
             "## Yönelme eki taşıyan referanslar", "", *panel_table(r["datives"]), "",
             "## Fiziksel ID ve karşı örnek denetimi", "",
             f"- Kesmesi kaldırılmış örneklerde, özgün yazımın tek anlamlı fiziksel kök ve bütün ek ID’leri "
             f"{ratio(exact, exact + controlled.get('physical_missed', 0))} eksik konumda yeniden bulundu. "
             f"Önceden var {controlled.get('physical_already_present', 0)}, özgün yazımda kodlanabilir referans yok "
             f"{controlled.get('physical_original_reference_unavailable', 0)}, özgün fiziksel yol çoklu "
             f"{controlled.get('physical_original_physical_ambiguous', 0)}, tamamlanmamış {controlled.get('physical_incomplete', 0)}.",
             f"- Cins isimlerde açılan yeni, birbirinden farklı kök–ek yollarının konumlar üzerinden toplamı "
             f"{common.get('new_paths', 0)}. Özgün cins isim yolunun A1’de zaten bulunduğu tamamlanmış "
             f"konumlarda sahte özel ad oranı {ratio(common.get('false_with_noun',0), common.get('original_reference',0))}.",
             f"- Bir özel ad örneğiyle girdi yazımı birebir aynı olan {r['shared_forms']} farklı cins isim yazımı var. "
             f"Bu alt grupta sahte aday {ratio(shared.get('false_open',0), shared.get('rows',0)-shared.get('incomplete',0))}.",
             f"- Ayrı ‘tarkana’ kontrolünde sonuç `{anchor['outcome']}`, fiziksel sonuç `{anchor['physical_outcome']}`. "
             f"Tarkan + yönelme için tanık ID’leri {example_ids}. Bu örnek panel sayılarına ayrıca eklenmedi.", "",
             "## Kapsam", "",
             f"{r['source']['sentences']} TRAIN cümlesi okundu. Fiziksel sözlükte ilk harfi büyük bir kök biçimi "
             f"olan {r['names']} özel ad lemması bulundu. Özel ad örneklerinde tam, çekimli referans yolu aranır. "
             "Cins isimlerde tek bir yeni PROPN yolu bile o konumu sahte açılış saydırır. Ölçülen olay aday üretimidir. "
             "Referanslar arşivin özgün etiketleridir. Özellikle doğal küçük harfli adlar azsa onların paydası ayrıca okunmalıdır.", "",
             "| Panel | Farklı girdi yazımı | Bilinen kök koşulunu geçemeyen | Hizalanamayan |",
             "|---|---:|---:|---:|"]
    for group, name in TITLES.items():
        lines.append(f"| {name} | {r['unique'][group]} | {r['excluded'].get(group+'_unknown_root',0)} | "
                     f"{r['excluded'].get(group+'_unaligned',0)} |")
    lines += ["", "Her kaynak konumu ve referansı `observations.jsonl.gz`, her girdinin özgün adayları, eklenen "
              "okumaları, fiziksel ID’leri ve denenmiş yazım tanıkları `paths.jsonl.gz` içindedir. Fiziksel tanık ID’leri "
              "düzeltilmiş yazıma aittir ve yerleşim/kesme ID’sini içermez."]
    return "\n".join(lines) + "\n"
