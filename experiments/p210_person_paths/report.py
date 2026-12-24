import json


def paths(keys):
    chains = []
    for key in keys:
        lemma, _, events, _ = json.loads(key)
        chains.append(" + ".join([lemma] + [event for event, _ in events]))
    return " / ".join(chains) or "—"


def render(r):
    c = r["counts"]
    verdict = "karşılandı" if r["success"] else "tam karşılanmadı"
    lines = ["# P210 · Kişi adı bağlamında tam ek yolu", "",
             f"Pilot hedefi {verdict}. Bağlam kolu dört kişi konumunda {c['people_physical_after']}/4 "
             f"tek doğru fiziksel yol verdi. P209 sonucu {c['people_physical_before']}/4, "
             f"en kısa zincir sonucu {c['people_physical_short']}/4.",
             "", f"P209’daki dört referansın {c['gold_retained']}/4 kadarı adaylar arasında kaldı. "
             f"Diğer konumların {c['untouched']}/{c['controls']} kadarında karar ve yollar korundu. "
             f"Kaybedilen referans yolu {c['lost_reference']}, yeni yanlış tek yol {c['new_wrong_single']}.",
             "", "| Birleşik kol · 313 konum | Doğru özel ad / 105 | Sahte özel ad / 208 | Tek doğru kanonik yol (tüm türler) | Tek yanlış | Çoklu |",
             "|---|---:|---:|---:|---:|---:|"]
    for arm, name in (("before","P209"),("short","Kısa zincir"),("context","Bağlam")):
        m = r["metrics"][arm]
        lines.append(f"| {name} | {m.get('PROPN/PROPN',0)} | {m.get('NOUN/PROPN',0)} | "
                     f"{m.get('single_correct',0)} | {m.get('single_wrong',0)} | {m.get('multiple',0)} |")
    lines += ["", "## Dört kişi adı konumu", "",
              "| Özgün hedef · cümle | P209 yolları | Kısa zincir | Bağlam | Gerekçe ve tanık | Tek doğru fiziksel yol |",
              "|---|---|---|---|---|---|"]
    for x in r["people"]:
        evidence = x["reason"] + (" · " + x["witness"] if x["witness"] else "")
        lines.append(f"| {x['source']} · {x['sentence']} | {paths(x['before'])} | {paths(x['shortest'])} "
                     f"| {paths(x['after'])} | {evidence} | {'evet' if x['physical_after'] else 'hayır'} |")
    lines += ["", "## Adlandırılmış kontroller", ""]
    for label,x in r["focus"].items():
        lines.append(f"- **{label}** · {x['sentence']}. Tür kararı `{x['stance']}`. Önce {paths(x['before'])}. "
                     f"Sonra {paths(x['after'])}. Referans {paths([x['reference']])}.")
        if label == "haber grupları":
            lines.append(f"  Özgün NOUN yolu arşiv envanterinde {'var' if x['noun_reference_in_pool'] else 'yok'}.")
    o = r["oracle"]
    lines += ["", "## 105 özel ad üzerinde kısa zincir denetimi", "",
              f"Doğru kök önceden verilince referans {o.get('unique',0)} konumda tek başına en kısa, "
              f"{o.get('tied',0)} konumda eşit uzunluktaki en kısa yollar arasında. "
              f"{o.get('discarded',0)} konumda daha kısa rakip referansı eliyor.",
              "", "Kararlar hedefin özgün harf biçimi, kesmesi ve referansı gizlenerek verildi. "
              "Tanı için P209 kişi desteği önkoşuldur. Sağdaki iyelikli baş bir ilgi bağını destekler. "
              "İkinci kişi iyeliği içeren rakibi elemek, görünür sahip ve kişi adı bağlamına dayalı pilot varsayımıdır. "
              "Bu sayımlar önceden incelenmiş TRAIN konumlarına aittir. Fiziksel ID dizileri ve bütün "
              "konumların karşılaştırmaları koşudaki `decisions.jsonl` dosyasındadır."]
    return "\n".join(lines) + "\n"
