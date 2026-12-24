import json


def render(r):
    c, source = r["counts"], r["witness"]
    verdict = "karşılandı" if r["success"] else "karşılanmadı"
    lines = ["# P214 · Başka soyadından ön ad tanığı", "",
             f"Pilot hedefi {verdict}. Önceki çekimser kararlardan {c.get('gains', 0)} konum tek doğru fiziksel "
             f"yol kazandı. Yeni yanlış yol sayısı {c.get('wrong_change', 0)}.", "",
             f"TRAIN kaynağında uygun bulunan {len(source['mentions'])} kayıt "
             f"{len(source['documents'])} ayrı belgeden geliyor. Panel ile ortak normalize cümle sayısı "
             f"{source['shared_sentences']}.", ""]
    for w in source["mentions"]:
        lines.append(f"- {w['phrase']} · belge {w['document']}, cümle {w['sentence']}, kaynak satırı {w['line']}.")
    for sid, reason in source["rejected"].items():
        lines.append(f"- {sid} tanık havuzuna girmedi ({reason}).")
    lines += ["", "| Kol | Doğru özel ad / 105 | Çekimser özel ad | Tek doğru fiziksel özel ad yolu | Sahte özel ad / 208 |",
              "|---|---:|---:|---:|---:|"]
    for key, name in (("P213", "P213"), ("window_transfer", "Ön ad tanığı + eylem yakınlığı"),
                      ("P214", "Ön ad tanığı + özne bağı")):
        m = r["totals"][key]
        lines.append(f"| {name} | {m.get('PROPN/PROPN', 0)} | {m.get('PROPN/abstain', 0)} | "
                     f"{m.get('one_physical_proper_correct', 0)} | {m.get('NOUN/PROPN', 0)} |")
    lines += ["", "| TRAIN bağlamı | Ön ad tanığı | Yakın eylem | Öznenin eylemi | P213 | Yakınlık kolu | P214 | Seçilen yol ve ID |",
              "|---|---|---|---|---|---|---|---|"]
    for x in r["focus"]:
        clue = x["evidence"]
        paths = []
        for key, arrays in x["proper_ids"].items():
            lemma, pos, events, _ = json.loads(key)
            label = " + ".join([lemma + "/" + pos] + [event for event, _ in events])
            paths.append(f"{label} {arrays}")
        docs = sorted({w["document"] for w in clue["witnesses"]})
        lines.append(f"| {x['name']} | {', '.join(docs) or '—'} | {clue['nearby'] or '—'} | "
                     f"{clue['verb'] or '—'} | {x['previous'][0]} | {x['window'][0]} | {x['current'][0]} | "
                     f"{' / '.join(paths) or '—'} |")
    lines += ["", f"P213'teki 12 tek doğru fiziksel yolun {c.get('previous_physical_preserved', 0)} tanesi korundu. "
              f"Önceden etkin karar ve yollar {c.get('active_preserved', 0)}/{c.get('active', 0)}, cins isimler "
              f"{c.get('common_preserved', 0)}/208, önceden incelenmiş karşı örnekler "
              f"{c.get('role_controls_preserved', 0)}/4. Pozitif hedef dışındaki konumlar "
              f"{c.get('other_preserved', 0)}/312 korundu.", "",
              "Bu sayımlar daha önce incelenen 313 TRAIN konumuna aittir. Bütün konumların kararları, "
              "gerekçeleri ve fiziksel ID dizileri koşu klasöründeki `decisions.jsonl` dosyasındadır."]
    return "\n".join(lines) + "\n"
