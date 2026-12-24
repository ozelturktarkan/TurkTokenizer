def render(result):
    rows = result["rows"]
    counts = result["counts"]
    verdict = "geçti" if result["passed"] else "karşılanmadı"
    lines = ["# P224 · Çekimli yer ve kurum başları", "",
             f"Pilot ölçütü **{verdict}**. İki ana hedefte kapanan eski kişi bağı **{counts['target']}/2**. "
             f"P223 ile aynı doğru fiziksel ID’yi veren kabul **{counts['person']}/9**.", "",
             "| TRAIN örneği | P223 kişi tanığı | P224 kişi bağı | Tanınan baş | P185 → P224 (yol ve ID) |",
             "|---|---|---|---|---|"]
    for r in rows:
        if r["cohort"] in ("target", "extra"):
            old, new = r["baseline"], r["final"]
            context = "açık" if r["person"] else "kapalı"
            lines.append(f"| {r['text']} | {r['previous_cue']} | {context} | {r['head'] or '—'} | "
                         f"{old['route']} {old['ids']} → {new['route']} {new['ids']} |")
    lines += ["", f"İki ek yer/kurum örneğinde kapanan bağ **{counts['extra']}/2**. Bu dört soyadı konumunda "
              "P223 dış belge oyu uygulanmaz. Burada ölçülen kazanım, yanlış bağlam tanığının elenmesidir.",
              "", "| Kişi | P223 ID | P224 ID | P224 kabulü |",
              "|---|---:|---:|---|"]
    for r in rows:
        if r["cohort"] == "person":
            lines.append(f"| {r['raw']} | {r['old']['ids']} | {r['final']['ids']} | {r['final']['route']} |")
    org, = (r for r in rows if r["cohort"] == "organization")
    lines += ["", f"Tabanlıoğlu Mimarlık için kişi denetimi olmadan {org['unguarded']['route']}, "
              f"P223 ile {org['old']['route']} {org['old']['ids']}, P224 ile {org['final']['route']} "
              f"{org['final']['ids']}. Diğer yer/kurum kontrollerinde aynı BPE ID’lerini koruyan "
              f"**{counts['place_org']}/33**.", "",
              "Bu sonuç, geliştirme sırasında görülmüş TRAIN cümlelerinde ölçüldü. "
              "Cümle konumları, A2 puanları ve tekil kararlar decisions.jsonl dosyasındadır.", ""]
    return "\n".join(lines)
