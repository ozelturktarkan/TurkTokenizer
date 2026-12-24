def render(r):
    table = r["regression"]["source"]
    lines = ["# P206 · Kişi adı ve cins isim", "",
             f"Üç hedefte doğru özel ad ID’si {r['gains']}/3. "
             f"Koruma ölçütü {'geçti' if r['safe'] else 'geçmedi'}.", "",
             "| Kişi bağlamı | P185 ID | Kuralın önerdiği ID* | P206 çıktı ID | Beklenen |",
             "|---|---:|---:|---:|---:|"]
    for t in r["primary"]:
        w = t["probe"]["witness"]
        proposal = str(w["proper_id"]) if w else "öneri yok"
        lines.append(f"| {t['word']} | {t['P185']['ids']} | {proposal} | {t['P206']['ids']} | {t['reference_id']} |")
    lines += ["", "*Öneri sütunu bütün bağlam kuralları açıkken alınan tanıdır. "
              "Yayımlanan fiziksel ID için P206 sütunu kullanılır.", "",
              f"Cins isimler {r['safe_common']}/10, görev, kurum ve başlık kontrolleri {r['safe_counter']}/9, "
              f"P185’in üç kazanımı ve bir vetosu {r['regression']['kept']}/4 korundu.", "",
              "| DEV | Doğru kabul | Referansla uyuşmayan | Belirsiz | BPE |",
              "|---|---:|---:|---:|---:|"]
    for arm, t in table.items():
        lines.append(f"| {arm} | {t['correct']} | {t['wrong']} | {t['unknown']} | {t['bpe']} |")
    lines += ["", f"DEV’de değişen konum {r['dev_changes']}, kaybedilen doğru kabul "
              f"{r['regression']['losses']['correct_lost']}, yeni yanlış, belirsiz veya hizasız yayın "
              f"{r['regression']['losses'].get('bad_publication', 0)}. CALIB’de {r['native_changes']} müdahalenin "
              f"{r['native_unsafe']} tanesi kabul veya tam referans denetimini geçemedi.", "",
              "| Kural | TRAIN fit (doğru/toplam, belge) | TRAIN eşik (doğru/toplam, belge) | Açık |",
              "|---|---:|---:|---|"]
    for group, roles in r["groups"].items():
        cells = []
        for side in ("fit", "threshold"):
            counts = roles[side]["outcomes"]
            cells.append(f"{counts.get('correct', 0)}/{sum(counts.values())}, {roles[side]['documents']}")
        lines.append(f"| {group} | {cells[0]} | {cells[1]} | {'evet' if group in r['enabled'] else 'hayır'} |")
    lines += ["", "Bütün odak cümleleri, tartışmalı referanslar ve iki kolun fiziksel ID’leri "
              "`focus.json` içindedir. Bu hedefler ve DEV daha önce geliştirmede kullanıldı."]
    return "\n".join(lines) + "\n"
