import json


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def render(r, rows):
    controls = r["controls"]
    lines = ["# P245 · Geri sözcüğünün isim bağı", "",
             f"Dokuz TRAIN hedefinde ham metinden bulunan başın konumu {r['linked']}/9 kez kaynakla eşleşti. "
             f"A3 yalın geri/ADJ yolunu {r['selected']}/9 kez seçti. "
             f"A2 fiziksel 217299 ID’sini {r['accepted']}/9 kez yayımladı. "
             f"Bunların {r['new_correct']} tanesi P244’e göre yeni doğru kabul.",
             f"Doğru baş ve doğru fiziksel kabul birlikte {r['linked_and_accepted']}/9 kez görüldü.", "",
             "## Zarf ve yönelme kontrolleri", ""]
    for group, label in (("adverb","14 gerçek zarf"), ("motion","Gerisin geri masaya dönmüş")):
        c = controls[group]
        lines.append(f"- {label} — aynı cümle ID’leri {c['emitted_same']}/{c['total']}, "
                     f"aynı A3 yolu {c['unchanged_a3']}/{c['total']}, doğru 217302 kabulü "
                     f"{c['correct_accepted']}/{c['total']}, tetiklenen isim bağı {c['links']}.")
    lines.extend(["", f"İşaretli konumlar dışındaki fiziksel değişim sayısı {r['changed_neighbors']}.",
                  "", "## Modele özel A2", "",
                  f"Ayrı eşik belgelerinden seçilen eşik {r['threshold']}."])
    for fold, label in (("fit","Öğrenme"), ("threshold","Eşik")):
        s = r["support"][fold]
        lines.append(f"- {label} bölümünde {s['rows']} sözcüğün {s['changed']} tanesinde yeni A3 yolu devreye girdi. "
                     f"Etiketi ve kabul uygunluğu doğrulanan {s['labeled']} yolun {s['correct']} tanesi referansla eşleşti.")
    if not r["support"]["fit"]["correct"] or not r["support"]["threshold"]["correct"]:
        lines.extend(["", "En az bir CALIB bölümünde bu değişim için doğru yol tanığı bulunmadı. "
                      "Paneldeki kabul sayısı, bu dar bağa özgü güvenilirlik ölçümü olarak kullanılamaz."])
    lines.extend(["", "## Konumlara göre kararlar", "",
                  "| Grup | Kaynak konumu | Bağlam | Bulunan baş veya çekimserlik gerekçesi | P244 yol / ID | P245 A3 | P245 A2 puanı / çıktı ID’leri |",
                  "|---|---|---|---|---|---|---|"])
    for row in rows:
        old, new = row["p244"], row["p245"]
        note = row["note"]
        cue = note["link"]["head_surface"] if note["link"] else note["reason"]
        start = row["start"]
        phrase = row["text"][max(0,start-12):start+30]
        choice = json.loads(new["key"])[1] if new["key"] else "∅"
        score = "∅" if new["score"] is None else f"{new['score']:.6f}"
        cells = [row["group"],row["sid"],phrase,cue,f"{old['route']} {old['emitted']}",
                 f"{choice} {new['ids']}",f"{score} · {new['route']} {new['emitted']}"]
        lines.append("| " + " | ".join(map(cell, cells)) + " |")
    lines.extend(["", "Seçilmiş TRAIN geliştirme paneli. Kaynak baş konumları yalnız değerlendirmede kullanıldı. "
                  "P185 taban, P244 ve P245 pilottur.", ""])
    return "\n".join(lines)
