def render(result):
    focus, counts, witness = result["focus"], result["counts"], result["witness"]
    def verdict(ok):
        return "geçti" if ok else "karşılanmadı"
    lines = [
        "# P217 · Virgül ve “şöyle” sonrasında konuşan kişi", "",
        f"Özne bağı ve karşılaştırma kolları **{verdict(result['role_success'])}**. "
        f"Fiziksel kök ID’si **{verdict(focus['exact'])}**. "
        f"Önceki kazanımlar dahil pilot ölçütü **{verdict(result['full_success'])}**.", "",
        f"> {focus['text']}", "",
        f"IMST TRAIN hedefi `{focus['sentence']}`. P216’dan gelen tanık “{witness['phrase']}”, "
        f"TRMOR TRAIN cümlesi `{witness['sentence']}`.", "",
        "| Kol | Bağlanan eylem | Fiziksel kök ID’si | Gerekçe |", "|---|---|---|---|",
    ]
    for title, key in (("Tanık ve virgül + şöyle","decision"),("Tanık ve bitişik fiil şartı","direct"),
                       ("Tanık kapalı","without_witness")):
        arm = focus[key]
        actor = "Mehmet Karamutlu → konuştu" if arm["speaker"] else "çekimser"
        ids = [seq for paths in arm["selected_ids"].values() for seq in paths]
        lines.append(f"| {title} | {actor} | {ids or '—'} | {arm['reason']} |")
    lines.extend(["", f"Maskeli yazım `{focus['word']}`. Referans yol `{focus['reference']}`. "
                  f"Donmuş envanterde özgün yazıma ait referans ID dizileri `{focus['reference_ids']}`. "
                  f"Maskeli yazımın adayları içinde bu yol {'var' if focus['reference_in_pool'] else 'yok'}. "
                  f"Aday araması (maskeli / özgün) {verdict(focus['complete'])} / {verdict(focus['original_complete'])}.", "",
                  f"Korunan karar ve ID dizileri P214’te {counts['P214_unchanged']}/313, "
                  f"P215’te {counts['P215_unchanged']}/2, P216’da {counts['P216_unchanged']}/1. "
                  f"P214’ün doğru fiziksel yolları {counts['exact_preserved']}/13, "
                  f"cins isim kararları {counts['common_preserved']}/208. "
                  f"Önceki panelde yeni kişi–eylem bağı {counts['new_links']}, yeni yanlış özel ad {counts['new_false_proper']}.", "",
                  "| Önceki kazanım | Sonuç |", "|---|---|"])
    for title,key in (("Şenol Güneş · çalıştırdığı","senol"),("Şenol Güneş · hatalarıyla oynadık","senol_negative"),
                      ("Ali Babaoğlu · dediği","babaoglu"),("Ali Dürüst · muhatap","durust"),
                      ("Mehmet Kanbur · ikram ettiği","kanbur"),("biz · tadına baktık","biz")):
        lines.append(f"| {title} | {verdict(counts[key])} |")
    lines.extend(["", "Bu sonuç önceden incelenmiş bir TRAIN cümlesine aittir. "
                  "P185 üretim kabulü ve yeni belgelerde genelleme ayrı ölçümlerdir.", ""])
    return "\n".join(lines)
