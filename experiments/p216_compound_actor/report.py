def render(result):
    def verdict(value):
        return "geçti" if value else "karşılanmadı"

    def actor(action):
        if not action:
            return "çekimser"
        return {"surname":"Mehmet Kanbur", "first_person_plural":"biz"}[action["actor"]]

    f, w, c = result["focus"], result["witness"], result["counts"]
    d, off = f["decision"], f["without_witness"]
    return "\n".join([
        "# P216 · İkram eden ve tadına bakan", "",
        f"Eylemlerin öznesi ve tanık karşılaştırması **{verdict(result['roles_ok'])}**. "
        f"Fiziksel yol ve önceki kazanımlarla birlikte pilot ölçütü **{verdict(result['full_success'])}**.", "",
        f"> {f['text']}", "",
        f"TRMOR TRAIN hedefi `{f['sentence']}`. Ön ad tanığı “{w['phrase']}”, cümle `{w['sentence']}`.", "",
        "| Eylem | Mehmet Can tanığı açık | Tanık kapalı |",
        "|---|---|---|",
        f"| ikram ettiği | {actor(d['relative'])} | {actor(off['relative'])} |",
        f"| tadına baktık | {actor(d['matrix'])} | {actor(off['matrix'])} |", "",
        f"**Ek yolu** · {d['reason']}. Maskeli yazım `{f['word']}`. "
        f"Referans kök ve ek zinciriyle eşleşme **{verdict(f['canonical_match'])}**. "
        f"Seçilen fiziksel ID dizileri `{[seq for paths in f['selected_ids'].values() for seq in paths]}`. "
        f"Özgün yazımdaki referans `{f['reference']}`, ID dizileri `{f['reference_ids']}`. "
        f"Eşleşme **{verdict(f['exact'])}**.", "",
        f"Kesmesiz biçimden taranan adaylarda referans {'var' if f['reference'] in f['candidates'] else 'yok'}. "
        "Soyadı adayları önceki pilotla aynı kayıtlı özel ad köklerinden gelir. "
        f"Aramanın tamamlanması maskeli yazımda **{verdict(f['complete'])}**, "
        f"özgün yazımda **{verdict(f['original_complete'])}**.", "",
        f"**Koruma** · P214 kararları ve ID dizileri {c['P214_unchanged']}/313, "
        f"tek doğru yollar {c['exact_preserved']}/13, cins isimler {c['common_preserved']}/208. "
        f"P215 kararları ve ID dizileri {c['P215_unchanged']}/2. "
        f"Önceki panelde yeni soyadı–eylem bağı {c['new_name_links']}, yeni yanlış özel ad {c['false_proper']}.", "",
        "| Korunan örnek | Sonuç |", "|---|---|",
        f"| Şenol Güneş’in çalıştırdığı · [98996, 223534] | {verdict(c['senol'])} |",
        f"| Şenol Güneş’in hatalarıyla oynadık · çekimser | {verdict(c['senol_negative'])} |",
        f"| Ali Babaoğlu’nun dediği · [110459, 223551] | {verdict(c['babaoglu'])} |",
        f"| Ali Dürüst ve hoca ile konuştum · çekimser | {verdict(c['durust'])} |", "",
        "Bu pilot önceden incelenmiş bir TRAIN cümlesini ölçer. İki eylem aynı gözleme aittir. "
        "P185 üretim kabulü ve bağımsız metinlerdeki başarı bu koşunun kapsamı dışındadır.", ""])
