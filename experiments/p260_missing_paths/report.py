"""Human-readable views over the same position records as cases.json."""
from collections import Counter
import json
from .audit import CUES, LEX, REL, STAGES


def clean(text):
    return " ".join(text.split()).replace("|", "&#124;").replace("<","&lt;").replace(">","&gt;")


def path(key):
    if not key:
        return "—"
    root, pos, events, final = json.loads(key)
    parts = [root+" "+pos] + [name+("→"+dst if dst != "-" else "") for name,dst in events]
    return clean(" + ".join(parts)+" / "+final)


def table(lines, title, groups, labels):
    lines.extend(["", "## "+title, "", "| Grup | Konum | Aday yok | Aday var | Biçim | Kök ve tür | Belge |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    for k, label in labels.items():
        c = groups[k]
        lines.append(f"| {label} | {c['positions']} | {c['empty']} | {c['positions']-c['empty']} | "
                     f"{c['forms']} | {c['typed']} | {c['docs']} |")


def render(s):
    t, stages = s["total"], s["stages"]
    missing = stages["no_lemma"]
    more = s["cues"]["improved"]["positions"]
    live = s["origin"].get("P21_LIVE",0)
    lines = ["# P260 · P259’da eksik kalan kaynak yolları", "",
        f"**{t['positions']} konum · {t['raws']} ham yazılış · {t['forms']} biçim · {t['docs']} belge**", "",
        f"{t['empty']} konumda aday yok. {t['positions']-t['empty']} konumda başka yollar var. "
        f"Tüm adaylar dikkate alınınca {more} konumda seçili yoldan daha yakın bir kök veya kök türü bulundu.", "",
        f"Kaynak kök yazılışı {missing['positions']} konumda P21’in sözlük envanterinde yok. "
        f"Bunlar {missing['roots']} ayrı kök yazılışı. Bu sayılar eklenecek madde sayısını vermez. "
        "Özel adlar, yazım, kaynak çözümlemesi ve kök sınırı ayrıca incelenmeli.", "",
        "P21 iç geliştirme arşivi kullanıldı. Yalnız yeni biçimlerdeki eksik yollar incelendi. "
        "Kaynak yolu varken başka yol seçilen 346 konum dışarıda. Yeni A2 veya A3 ölçümü, "
        "bağımsız doğruluk iddiası, eğitim ve TEST erişimi yok.",
        "", "Koşu dizininde cases.json her geçişi, inventory.json kanonik anahtarları ve fiziksel izleri, "
        "KAYITLAR.md bağlamları gösterir. Biçim, kök ve belge sayıları her satırda ayrıca tekilleştirilir. "
        "Aynı biçim veya belge birden çok gruba girebilir."]
    table(lines,"İki başlangıç grubu",s["arms"],{"empty":"Aday yok","other":"Başka aday var"})
    lines.extend(["", "## Seçilen yol ile bütün adayların karşılaştırması", "",
                  "| Kaynağa göre | Seçilen yol | Tüm adaylarda en yakın eşleşme |",
                  "|---|---:|---:|"])
    for k, label in REL.items():
        lines.append(f"| {label} | {s['selected'][k]['positions']} | {s['all'][k]['positions']} |")
    lines.extend(["", "Önce aynı kök ve tür, ardından aynı kök yazılışı aranır. Hiçbir adayın tam yolu "
                  "kaynağa eşit olamaz. Böyle bir eşleşme görülürse koşu durur."])
    table(lines, "İlk gözlenebilen ayrım", stages, STAGES)
    lines.extend(["", "Her geçiş tek satıra girer. Başlangıç denetimi P21’in ham biçim, gövde ve giriş kurallarını izler. "
                  "Başlangıçtan sonra yolun eksik kalması ek kuralı, yüzey, temsil veya kaynak farkından gelebilir. "
                  "Bu tablo tek başına hangi geçişin yanlış olduğunu göstermez."])
    table(lines, "Sabit sözlük envanteri", s["lexical"], LEX)
    lines.extend(["", "Tam kök yazılışı ve başlangıç türü kullanılır. Ek okumalar P21’in ad, yazım, bağlı gövde "
                  "ve birleşik gövde kayıtlarını içerir. Bunlar ayrı bir ön sözlük maddesi sayılmaz.", "",
                  "## Etiketli eğitim desteği ile sözlük kesişimi", "",
                  "| Eğitimde | Kök yok | Yalnız başka tür | Kök ve tür mevcut | Yalnız ek okumada | Toplam |",
                  "|---|---:|---:|---:|---:|---:|"])
    for k, label in (("unseen","Kök yazılışı görülmemiş"),("other","Yalnız başka türle görülmüş"),
                     ("known","Aynı kök ve tür görülmüş")):
        cells = s["by_training"][k]
        lines.append("| "+label+" | "+" | ".join(str(cells[x]) for x in LEX)+f" | {sum(cells.values())} |")
    table(lines,"Birlikte görülebilen inceleme işaretleri",s["cues"],CUES)
    lines.extend(["", "İşaretler toplanmaz. Kaynak alternatifleri P15 kaydındaki diğer çözümlemelerdir. "
                  "A1 adaylarıyla kesişmeleri, seçili yorumun doğruluğunu kanıtlamaz. Vurgu ve düzeltme "
                  "işaretleri yalnız karşılaştırmada kullanıldı. Özel adlar ve kısaltmalar ayrıca okunmalı.", "",
                  "## İzlenebilirlik", "",
                  f"Arşivden {t['raws']-live} ham yazılış alındı. Arşiv dışı sabit A1 çağrısı {live}. "
                  "Ham yazılışların dağılımı " + ", ".join(f"{k} ({n})" for k,n in sorted(s["origin"].items())) + ".",
                  "", "A1 sözleşmesi " + chr(96)+s["a1"]+chr(96)+". P259 koşusu "+s["p259"]+".",
                  "", "Kararlı sözlük, morfotaktik kurallar, kimlikler ve kaynak etiketleri korundu."])
    return "\n".join(lines)+"\n"


def detail(rows):
    lines = ["# P260 · Bağlam ve aday kayıtları", "",
             "Her konum bir kez gösterilir. Önce adaysız, sonra başka aday bulunan kayıtlar gelir. "
             "Tam metin, sözlük girdileri ve diğer kaynak yorumları cases.json içinde. "
             "Aday sütununda aynı kanonik yol yalnız bir kez gösterilir."]
    pairs = [r for r in rows if r["name_witnesses"]]
    if pairs:
        lines += ["","## Aynı belgedeki özel ad karşılıkları","",
                  "Yalnız bu incelemedeki 767 konum kullanılır. Kesmesiz sözcüğün yazılışı, kesmeli örneğin "
                  "özel ad köküyle eşleşir. Bağlamda aynı kişiye veya varlığa gönderme ayrıca incelenmelidir.",
                  "", "| Kesmesiz örnek | Kaynak yolu | Kesmeli özel ad ve kaynak yolu |","|---|---|---|"]
        for r in pairs:
            other = "<br>".join(f"{clean(w['raw'])} ({w['id']} / {w['unit']}) · {path(w['gold_key'])}"
                                for w in r["name_witnesses"])
            lines.append(f"| {clean(r['raw'])} ({r['id']} / {r['unit']}) | {path(r['gold_key'])} | {other} |")
    for has, title in ((False, "Hiç aday yok"),(True,"Başka adaylar var")):
        lines += ["","## "+title]
        for k,label in STAGES.items():
            group = [r for r in rows if r["stage"]==k and bool(r["candidate_count"])==has]
            if not group:
                continue
            repeated = Counter(r["form"] for r in group)
            group.sort(key=lambda r:(-repeated[r["form"]],r["form"],r["document"],r["id"],r["unit"]))
            lines += ["",f"### {label} ({len(group)})", "",
                      "| Konum | Bağlam | Kaynak | A3 seçimi | Bütün adaylar | İşaretler |",
                      "|---|---|---|---|---|---|"]
            for r in group:
                a,b,txt = r["start"],r["end"],r["text"]
                context = clean(txt[max(0,a-42):a]+"【"+txt[a:b]+"】"+txt[b:b+42])
                keys = "<br>".join(path(x) for x in r["candidate_keys"]) or "—"
                flags = "<br>".join(CUES[x] for x in r["cues"]) or "—"
                lines.append(f"| {r['id']} / {r['unit']} | {context} | {path(r['gold_key'])} | "
                             f"{path(r['selected_key'])} | {keys} | {flags} |")
    return "\n".join(lines)+"\n"
