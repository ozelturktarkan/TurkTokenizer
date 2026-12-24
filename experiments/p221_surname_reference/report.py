from .pilot import ARMS


LABELS = {"baseline": "P185", "corrected": "Düzeltme", "person": "Düzeltme + kişi bağı",
          "other_doc_corrected": "Başka belgeden düzeltme", "other_doc_person": "Başka belgeden düzeltme + kişi bağı"}
GROUPS = {"place_org": "Yer ve kurum", "missing": "A1 yolu eksik Eskioğlu", "workshop": "Atölye bağlamı",
          "detached": "Ayrı yazılmış ek", "inflected": "Çekimli ve diğer ekli biçimler"}


def render(result):
    target = result["counts"]["target"]
    main = target["person"]["opened"]
    cross = target["other_doc_person"]["opened"]
    lines = ["# P221 · Yalın soyadlarında A2 kabulü", "",
             f"76 doğru fiziksel yolda kişi bağı koşuluyla **{main}/76** ek kabul var. "
             f"Hedef belge ve eşleşen cümleler düzeltme tanıklarından çıkarılınca **{cross}/76** ek kabul var.",
             "", "| Kol | Kabul / 76 | Açılan farklı soyadı | Açılan belge |",
             "|---|---:|---:|---:|"]
    for arm in ARMS:
        c = target[arm]
        lines.append(f"| {LABELS[arm]} | {c['accepted']} | {c['surnames']} | {c['documents']} |")
    lines.extend(["", f"Yerel kişi desteği {result['person_support']}/76 konumda görüldü. "
                  f"Aynı yazım için başka belgeden düzeltme tanığı {result['other_doc_support']}/76 konumda bulundu.",
                  "", "## Mahmut Zeytinoğlu ve Zeytinoğlu Caddesi", "",
                  "| Cümle | Yakın metin | Yerel kanıt | P185 puanı | Düzeltilmiş puan | Eşik | "
                  "Yalnız düzeltme | Kişi bağıyla | Başka belge + kişi bağı |", "|---|---|---|---:|---:|---:|---|---|---|"])
    for r in result["zeytin"]:
        a = r["arms"]
        local = r["text"][max(0, r["start"]-28):r["end"]+18].replace("|", " ")
        def score(arm, field):
            val = arm[field]
            return "—" if val is None else f"{val:.4f}"
        def route(arm):
            return str(arm["ids"]) if arm["accepted"] else "BPE"
        lines.append(f"| {r['sentence']} | {local} | {r['cue']} | {score(a['baseline'],'score')} | "
                     f"{score(a['corrected'],'score')} | {score(a['corrected'],'threshold')} | "
                     f"{route(a['corrected'])} | {route(a['person'])} | {route(a['other_doc_person'])} |")
    lines.extend(["", f"İki açık Mahmut Zeytinoğlu geçişinde kişi koşuluyla {result['full_names_open']}/2 kabul var. "
                  f"İki ön ad ve cadde için bağlam kontrolü {'geçti' if result['context_distinguishes'] else 'karşılanmadı'}.",
                  "", "| Karşı örnek | Konum | Yalnız düzeltmeyle yeni kabul | Kişi bağıyla yeni kabul | "
                  "Başka belge + kişi bağıyla yeni kabul |", "|---|---:|---:|---:|---:|"])
    for group, label in GROUPS.items():
        c = result["counts"][group]
        lines.append(f"| {label} | {c['baseline']['rows']} | {c['corrected']['opened']} | {c['person']['opened']} | "
                     f"{c['other_doc_person']['opened']} |")
    lines.extend(["", f"İki kişi koşullu kolda kontrollerin P185 karar ve ID eşitliği "
                  f"**{'korundu' if result['protected'] else 'bozuldu'}**.",
                  "", "Tam düzeltme aynı TRAIN konumlarının etiketlerini kullanır. Diğer belge kolu yalnız "
                  "düzeltme tanıklarını ayırır. Bütün kollar P185’in mevcut TRAIN geçmişini paylaşır. "
                  "Kabul sayıları bu paneldeki tanısal sonuçlardır.", ""])
    return "\n".join(lines)
