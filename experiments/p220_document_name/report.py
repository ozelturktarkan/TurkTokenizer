def render(result):
    rows = result["focus"]
    verdict = "geçti" if result["full_success"] else "karşılanmadı"
    lines = ["# P220 · Belge içinde tam ad-soyad tekrarı", "",
             f"Pilot ölçütü **{verdict}**. Sekiz özgün TRAIN konumu ve bir varsayımsal kurum kontrolü incelendi.",
             "", "| Cümle | Hedef | Yerel unvan | Önceki tam eşleşme | Kurum başı | Belleksiz ID | Bellekle ID |",
             "|---|---|---|---|---|---|---|"]
    for r in rows.values():
        e = r["evidence"]
        witness = e["witness"]
        local = r["local"]
        lines.append(f"| {r['sentence']} | {r['raw']} | {local['title'] if local else '—'} | "
                     f"{witness['sentence'] if witness else '—'} | {e['organization_head'] or '—'} | "
                     f"{r['no_memory_ids'] or '—'} | {r['physical']['selected'] or '—'} |")
    repeat = rows["mustafa_repeat"]
    osman = [rows[k] for k in ("osman_ins", "osman_nom_1", "osman_nom_2")]
    loose = sum(any(w["pair"] == ["faruk", "çelik"] for w in r["evidence"]["surname_only"]) for r in osman)
    wrong = sum(r["evidence"]["transfer"] for r in osman)
    stress = result["stress"]
    yn = lambda value: "evet" if value else "hayır"
    lines.extend(["", f"Mustafa Doğan tekrarında özgün tam yol ile fiziksel ID eşleşmesi **{yn(repeat['reference_match'])}**.",
                  f"Osman Çelik için yalnız soyadı kullanıldığında Faruk tanığı **{loose}/3** konumda eşleşti. "
                  f"Tam ad şartıyla yanlış aktarım **{wrong}/3**. Osman metinde ayrı bir kişidir. "
                  "TRMOR iki yalın Çelik konumunu NOUN olarak etiketliyor. Bu kontrol unvanın kime ait olduğunu ölçer.",
                  "", "Özgün belgede önce “Uğur Mumcu’ya ait bir kitap”, sonra “Uğur Mumcu Vakfı” geçiyor. "
                  "Ayrı kontrolde önceki tam çift belleğe doğrulanmış varsayılarak verildi. "
                  f"Kurum freni kaldırılınca kişi bağı **{yn(stress['without_org_guard'])}**, "
                  f"fren etkinken **{yn(stress['transfer'])}**.", "",
                  "| Kontrol | Sonuç |", "|---|---|"])
    labels = {"archived_anchor":"P219’daki Mustafa Doğan unvanı ve ID’si", "mustafa_repeat":"Mustafa Doğan tekrarı",
              "osman_guard":"Üç Osman Çelik konumunda doğru kişiye ait tanık şartı",
              "foundation_natural":"Özgün vakıf cümlesi", "foundation_stress":"Bellek doluyken kurum freni",
              "complete_pools":"Fiziksel aday aramalarının tamamlanması"}
    for key, value in result["checks"].items():
        lines.append(f"| {labels[key]} | {'geçti' if value else 'karşılanmadı'} |")
    lines.extend(["", "Bu ölçüm bilinen TRAIN belgelerinde kişi bağı ve aday ID önerisini kapsar. "
                  "P185 A3 ve A2 kimlikleri sonuç kaydında bulunur. P185 kabul oranı bu pilotta ölçülmedi.", ""])
    return "\n".join(lines)
