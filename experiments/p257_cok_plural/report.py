"""No source labels for çok in the context list. They remain available in train.json."""
import json

from .audit import BANDS, FINAL, KINDS


def render(result):
    total = result["all"]
    lines = ["# P257 · “Çok” sözcüğünden sonraki çoğul adlar", "",
             f"{total['rows']} TRAIN konumu, {total['docs']} belge, {total['locations']} ayrı metin ve konum. "
             f"P255’ten {result['archive_rows']} kayıt kullanıldı. Kalan kayıtlar için "
             f"{result['new_texts']} metinde {result['new_locations']} ayrı konum incelendi.", "",
             "P254 puanı ve eşiği değişmedi. Ortak öneri, iki A3’ün hedefte zarf yolunda birleşmesiyle birlikte "
             "P255’in yönlendirme, kodlama ve kabul koşullarının sağlandığı anlamına gelir. "
             "Eşik altındaki ve eşiği tanımsız örnekler kabul sayılmaz.", "",
             "## Son olayı çoğul olan ortak ad yolları", "",
             "Aynı sağ komşu için P185 ve P249 tam kanonik yolda birleşmelidir. "
             "ADV ve diğer türler “çok”un kaynak etiketidir. Belge ve bağlam sayıları satır içinde tekilleştirildi.", "",
             "| Puan grubu | Hedefte ortak öneri | Sağ yol | Kayıt | Belge | Bağlam | ADV | DET | ADJ | Diğer | Zarf dışı belge | Sağ yol kaynakla aynı |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for code, name in BANDS.items():
        group = result["bands"][code]
        for side, answer in (("shared","Evet"),("other","Hayır")):
            for k in FINAL:
                c = group["kinds"][k][side]
                pos = c["target_pos"]
                other = c["rows"] - sum(pos.get(p,0) for p in ("ADV","DET","ADJ"))
                lines.append(f"| {name} | {answer} | {KINDS[k]} | {c['rows']} | {c['docs']} | {c['signatures']} "
                             f"| {pos.get('ADV',0)} | {pos.get('DET',0)} | {pos.get('ADJ',0)} | {other} "
                             f"| {c['non_adv_docs']} | {c['right_comparison'].get('match',0)} |")
    lines.extend(["", "## Bütün TRAIN kayıtlarının dağılımı", "",
                  "| Puan grubu | Hedefte ortak öneri | Diğer | Toplam |", "|---|---:|---:|---:|"])
    for code,name in BANDS.items():
        pair = result["bands"][code]["total"]
        a,b = pair["shared"]["rows"],pair["other"]["rows"]
        lines.append(f"| {name} | {a} | {b} | {a+b} |")
    lines.extend(["", "| Sağ komşu | Kayıt |", "|---|---:|"])
    for kind, item in result["by_kind"].items():
        lines.append(f"| {KINDS[kind]} | {item['rows']} |")
    lines.extend(["", "## Yorum sınırı", "",
                  "Bu bir TRAIN incelemesi. P254 puanları belge grubu dışarıda bırakılarak hesaplandı. "
                  "Donmuş A3 modelleri bu belgeleri görmüş olabilir. Ortak önerisi olmayan örnekler "
                  "bir zarf kabulünün yanlış olduğu yönünde doğrudan kanıt sağlamaz.", "",
                  f"İki modelden birinin veya kaynağın çoğul içerdiği {result['review_rows']} konum "
                  "[bağlam listesinde](COGUL.md). Süre bildiren kullanımlar bu listede cümleye göre "
                  "incelenmeli. Kök adına göre otomatik zaman sınıfı atanmadı.", "",
                  "Yeni kural, eğitim, CALIB, DEV veya kapalı TEST çalışması yapılmadı. P21 sabit kaldı."])
    return "\n".join(lines) + "\n"


def show_path(key):
    if not key:
        return "—"
    root,pos,events,final = json.loads(key)
    chain = " → ".join([root+" ("+pos+")", *(tag for tag,_ in events)])
    return chain + " → " + final


def examples(rows):
    lines = ["# P257 · Çoğul bağlamları", "",
             "Önce sağdaki adın bağlamda süre, takvim veya başka bir kavram bildirip bildirmediğine bak. "
             "Birden fazla okuma varsa belirsiz bırak. “Çok”un kaynak türü, puanı ve ortak öneri durumu "
             "bu listede gizli. Ayrıntılar aynı kayıt ve birim numarasıyla train.json içinde.", ""]
    selected = [r for r in rows if r["review_plural"]]
    def order(r):
        key = r["right_key"] or r["right_gold_key"] or r["neighbor"]["p185_key"] or r["neighbor"]["p249_key"]
        return (r["right_kind"] not in FINAL,json.loads(key)[0],r["id"],r["unit"])
    for r in sorted(selected, key=order):
        n = r["neighbor"]
        text = r["text"]
        start,end = r["start"], r["right_start"] + len(r["right"])
        lines.extend([f"## {r['id']} · birim {r['unit']} · {KINDS[r['right_kind']]}", "",
                      "> " + text[:start] + "**" + text[start:end] + "**" + text[end:], "",
                      "- P185 · " + show_path(n["p185_key"]), "- P249 · " + show_path(n["p249_key"]),
                      "- Sağ sözcüğün kaynağı · " + show_path(r["right_gold_key"]), ""])
    if not selected:
        lines.append("Çoğul içeren örnek bulunamadı.")
    return "\n".join(lines) + "\n"
