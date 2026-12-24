"""Konum, karar, eksiksiz dayanak ve kaynak kaybı ayrı ölçülür."""
from .bag import FLAGS,MODES,LABELS

NAMES={"object":"nesne","defer":"ertele","absent":"iz yok","outside":"dal dışı"}


def label(key):
    return NAMES.get(key,key)


def show(value):
    return "evet" if value else ("hayır" if value is False else "—")


def names(seq):
    return ", ".join(seq) or "—"


def report(result):
    totals=result["totals"]
    groups=totals["groups"]
    designs=totals["design"]
    last=groups["all"]["joint"]
    branch=groups["branches"]["joint"]
    inv=totals["inventory"]
    lines=["# P451 · Eylem adı, olumsuz emir ve olumsuz eylem adı","",
        f"Son koşulda görev ve tam yol desteği birlikte {last['joint']}/33 konumda beklentiyle uyuştu. "
        f"Dört dalın kendi ölçümünde {branch['branch_joint']}/32 eşleşme var. "
        f"Ayrı tasarımlar {designs['joint']['matched']}/16.","",
        "P405, P415 ve P342’de görülmüş TRAIN verisi kullanıldı. Altı “tanımlama” için beklenti ajan önerisidir. "
        "Bir destek fiili nesnesi 33 içinde ayrı tutulur. Bu sonuçlar bağımsız doğruluk ölçümü sağlamaz.","",
        "## Karşılaştırma","",
        "| Kanıt | Görev | Adres | Dayanak yolu | Tam uyum | Farklı karar | Erteleme | İz yok | Tasarım |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m,title in zip(MODES,LABELS):
        g=groups["all"][m]
        lines.append(f"| {title} | {g['role_match']} | {g['address']} | {g['head_key']} | {g['joint']}/33 | "
                     f"{g['wrong']} | {g['deferred']} | {g['absent']} | {designs[m]['matched']}/16 |")
    lines+=["","Tam uyum için beklenen görev, hedef anahtarı ve dayanağın adresi ile anahtarı birlikte aranır. "
        "T03’te yan cümle olumsuzluğu, T33’te tamlayan da bu ölçüte girer.","",
        "| Beklenen görev | Sonda emir | Yerel | Paralel | Açıklama dahil | Son koşulda uyuşmayan |",
        "|---|---:|---:|---:|---:|---|"]
    for k in (*FLAGS,"object"):
        counts=groups[k]
        values=" | ".join(f"{counts[m]['joint']}/{counts[m]['n']}" for m in MODES)
        lines.append(f"| {label(k)} | {values} | {names(counts['joint']['failed'])} |")
    lines+=["","## Altı ad ve bir olumsuz eylem adı","",
        "| Kod | Konum | Beklenti | Karar | Beklenen dayanak | Bulunan | Ek dayanak | Uyum | Kalan yol |",
        "|---|---|---|---|---|---|---|---|---:|"]
    for r in result["rows"]:
        q=r["question"]
        if q["group"]=="emir":
            continue
        s=r["modes"]["joint"]
        lines.append(f"| {r['code']} | {q['position']} | {label(q['role'])} | {label(s['role'])} | "
                     f"{q['anchor']['raw']} | {(s['anchor'] or {}).get('raw','—')} | {show(s['extra'])} | "
                     f"{show(s['joint'])} | {len(s['kept'])} |")
    lines+=["","T06’da “bir tanımlama yapıyor” nesne olarak sınanır. Bu karar tek başına P416 dalı açmaz. "
        "T33’teki “görmemesi” ile P450 M10’un cümle sınırları ve adaylarının eşliği · "
        +show(result["overlap"]["units_same"])+".","",
        "## Adaylar ve riskler","",
        f"İz bulunan hedef {inv['available']}/33. Kaynak anahtarı {inv['original_available']}/33, "
        f"beklenen anahtar {inv['preferred_available']}/33 konumda erişilebilirdi. "
        f"Son koşulda tek yol ve tam uyum {last['unique']}/33 konumda görüldü.","",
        f"- Varsayımsal süzmede dışarıda kalan eski kaynak yolları · {names(last['excluded'])}.",
        f"- Erişilebilir arşiv tercihlerinden kaybolanlar · {names(last['lost'])}.",
        f"- Altı “tanımlama” için tanım + la + ma alternatifi {inv['alternate_available']}/6 konumda mevcuttu. "
        f"Kaybolanlar · {names(last['alt_lost'])}.",
        f"- Çoğul hitaplı 26 olumsuz emirde tam uyum {groups['emir']['joint']['joint']}/26. "
        "Tekil emirler için ayrı tasarımlara bakılmalı.",
        f"- Ana cümlelerde hedef adresler dışındaki ek iz sayısı {totals['extra']}. Bu izler paydada yok.","",
        "## Ayrı tasarımlar","",
        "| Kod | Yapı | Beklenti | Karar | Uyum |","|---|---|---|---|---|"]
    for r in result["controls"]:
        s=r["modes"]["joint"]
        q=r["question"]
        lines.append(f"| {r['code']} | {q['label']} | {label(q['role'])} | {label(s['role'])} | {show(s['match'])} |")
    lines+=["","P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
        "[132 karşılaştırma](inceleme.tsv) · [İzler](izler.jsonl) · [Kararlar](karsilastirma.json) · "
        "[Kontroller](kontroller.json) · [Sonuç verisi](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
