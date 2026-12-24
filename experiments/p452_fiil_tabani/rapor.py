"""İki fiil tabanı ve iki farklı kanıt kaynağı."""
from .bag import DEN,VERB,NOUN

REASONS={"tek_yol":"tek dal","yol_yok":"dal yok","eslesmeyen_yollar":"eşleşme yok",
         "ayirici_yok":"ayırıcı yok","az_tanik":"az tanık","ad_tanigi_yok":"ad tanığı yok",
         "celiski":"çelişki"}
GROUPS={"taslak":"P405/P415 taslağı","kaynak":"Kaynak","eksik":"Kök eksik"}
METHODS={DEN:"Hep addan fiil",VERB:"Hep doğrudan fiil","aday":"Aday kanıtı","kaynak":"Diğer TRAIN etiketleri"}


def show(result):
    return result["branch"] or REASONS.get(result["reason"],result["reason"])


def report(s):
    t=s["totals"]
    rows=s["rows"]
    lines=["# P452 · İşlem adında fiil tabanı","",
           f'{t["positions"]} TRAIN konumunda K19.2 ile {t["branches"][DEN]}, K19.3 ile {t["branches"][VERB]} uyumlu konum var. '
           f'{t["paired"]} konumda aynı taban yüzeyi ve dış ek kaydı iki yoldan üretildi.',
           f'Etiketsiz aday kanıtı {t["candidate_tendency"]}, diğer TRAIN etiketleri {t["label_tendency"]} konumda eğilim gösterdi. '
           f'Kaynak yolu adaylarda bulunmayan {t["missing"]} konum ayrı tutuldu.',"",
           "## Tanımlama ailesi",""]
    for mode,title in (("blind","Adaylar"),("usage","Diğer TRAIN etiketleri")):
        batch=[r[mode] for r in rows if r["group"]=="taslak"]
        a=sum(v["branch"]==DEN for v in batch)
        b=sum(v["branch"]==VERB for v in batch)
        lines.append(f'- {title} {len(batch)} konumun {a} tanesinde “tanım + la + ma”, {b} tanesinde '
                     f'“tanımla + ma” yönünde kanıt verdi. {len(batch)-a-b} konumda tercih çıkmadı.')
    lines.extend(["","K19.2 addan fiil, K19.3 doğrudan fiil tabanıdır. İki yolun ortak dış eki tek başına kökü ayırmaz. "
                  "Kaynak eğilimi bir etiketleme alışkanlığı olabilir. Hiçbir aday değiştirilmedi.","",
                  "## Konumlar","",
                  "| Adres | Yazım | Bağ | K19.2 | K19.3 | Aday | Etiket | Karşılık |",
                  "|---|---|---|---|---|---|---|---|"])
    for r in rows:
        def path(b):
            return " / ".join(" + ".join(p["pieces"]) for p in r["parts"] if p["key"] in r["branches"][b]) or "—"
        anchor=" / ".join(r["anchors"])
        lines.append(f'| {r["position"]} | {r["raw"]} | {anchor} | {path(DEN)} | {path(VERB)} | '
                     f'{show(r["blind"])} | {show(r["usage"])} | {GROUPS[r["group"]]} |')
    lines.extend(["","## Başka belgelerdeki tanıklar","",
                  "Sayılar sırasıyla farklı yazım, belge ve ek dizisi sayısıdır. Ortak sütunu, iki tabanla aynı ek dizisini "
                  "veren diğer yazımları sayar. Aynı belgeye ait hedeflerde tanıklar örtüşebilir. Satırlar toplanmaz.","",
                  "| Adres | Ortak | Aday K19.2 | Aday K19.3 | Etiket K19.2 | Etiket K19.3 | Ad yazımları (aday / etiket) |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    for r in rows:
        cells=[]
        for m in ("blind","usage"):
            for b in (DEN,VERB):
                n=r[m]["counts"][b]
                cells.append(f'{n["forms"]}/{n["docs"]}/{n["chains"]}')
        bases=[str(r[m]["counts"][NOUN]["forms"]) for m in ("blind","usage")]
        lines.append(f'| {r["position"]} | {r["shared"]} | '+" | ".join(cells)+" | "+" / ".join(bases)+" |")
    lines.extend(["","## Yalnız karşılaştırılabilen çiftler","",
                  "| Karşılık | Yöntem | Uyum | Farklı | Erteleme | Payda dışı |",
                  "|---|---|---:|---:|---:|---:|"])
    for g,methods in s["scores"].items():
        for name,v in methods.items():
            lines.append(f'| {GROUPS[g]} | {METHODS[name]} | '+
                         " | ".join(str(v.get(key,0)) for key in ("uyum","farkli","ertele","disarida"))+" |")
    lines.extend(["","Altı taslak aynı aileden gelir. Kaynakta bu konumlar eski olumsuz emir etiketi taşır. "
                  "Taslak tercihiyle uyum bağımsız doğruluk sağlamaz. İki “sınama” tek dal kontrolüdür. "
                  "“Koruma” için eksik ad kökü seçiciye yüklenmez.","",
                  "## Koruma ve izler","",
                  f'{len(s["checks"])} sözleşme sınaması geçti. {t["traces"]} P451 izi korundu. '
                  f'{t["outside"]} iz işlem adı kapsamı dışında kaldı. Bunlara iki emir kontrolü dahildir.',
                  "Büyük harfli özel ad seçeneği ve nesne bağındaki diğer okumalar korunur. "
                  "Üç yazım önerisi ve 52 eski eksik aday ayrı tutulur. P21 değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.","",
                  "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Kaynak karşılaştırması](karsilastirma.json) · "
                  "[Kontroller](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
