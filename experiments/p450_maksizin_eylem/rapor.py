"""Bağ adresini, baş anahtarını ve zarf-fiil yolunu ayrı göster."""
from .bag import LABELS,MODES


def mark(v):
    return "evet" if v else ("hayır" if v is False else "—")


def word(v):
    return (v["witness"] or {}).get("raw","—")


def names(seq):
    return ", ".join(seq) or "—"


def report(res):
    totals=res["totals"]
    groups=totals["groups"]
    inventory=totals["inventory"]
    ctl=totals["controls"]
    last=groups["all"]["joint"]
    shared=res["overlap"]
    lines=["# P450 · K13.6 · -maksızın ve -meksizin","",
        f"Son koşulda baş adresi {last['address']}/24, başın kaynak yolu {last['head_supported']}/24, "
        f"baş ile teknik zarf-fiil yolu birlikte {last['joint']}/24 konumda arşivle uyumlu. "
        f"Farklı baş {last['wrong']}, erteleme {last['deferred']}.","",
        "P342’de daha önce incelenen TRAIN verisi. İki INNER 1 cümlesi de geliştirme verisidir. "
        "Bağ hedefleri ajan önerileridir. Kök seçimi ve çatı yorumu ayrı izleniyor.","",
        "## Bağ ve yol karşılaştırması","",
        "| Koşul | K13.6 | Baş adresi | Baş yolu | Birlikte | Farklı baş | Erteleme | Tasarım |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m,title in zip(MODES,LABELS):
        g=groups["all"][m]
        lines.append(f"| {title} | {g['link']} | {g['address']} | {g['head_supported']} | {g['joint']}/24 | "
                     f"{g['wrong']} | {g['deferred']} | {ctl[m]['matched']}/14 |")
    lines+=["","Birlikte uyum için doğru baş adresi, o başta P435 kaynak anahtarının bulunması ve "
            "P342’deki kök ile çatıyı koruyan teknik zarf-fiil yolunun K13.6 kümesinde kalması gerekir.","",
            "| Grup | İlk eylem | Çekim | Yan cümle ve mastar | Tüm kanıtlar |",
            "|---|---:|---:|---:|---:|"]
    for key,title in (("inner0","TRAIN · INNER 0"),("inner1","TRAIN · INNER 1"),("finite","Çekimli baş"),
                      ("nonfinite","Fiilimsi baş"),("other_texts","P449 ortak cümlesi hariç")):
        col=groups[key]
        lines.append("| "+title+" | "+" | ".join(f"{col[m]['joint']}/{col[m]['n']}" for m in MODES)+" |")
    lines+=["","Gruplar birbiriyle örtüşür. Yalnız ilk iki satırın toplamı 24 konumdur.","",
            "## Konumlar","",
            "| Kod | Biçim | Beklenen | İlk eylem | Çekim | Son karar | Kanıt | Baş yolu | Birlikte |",
            "|---|---|---|---|---|---|---|---|---|"]
    for r in res["rows"]:
        q=r["question"]
        scores=r["modes"]
        s=scores["joint"]
        lines.append(f"| {r['code']} | {q['raw']} | {q['head']} | {word(scores['near'])} | "
            f"{word(scores['finite'])} | {word(s)} | {(s['witness'] or {}).get('kind','—')} | "
            f"{mark(s['head_supported'])} | {mark(s['joint'])} |")
    lines+=["",f"Son koşulda birlikte uyum görülmeyenler · {names(last['failed'])}.",
        "",f"P449 S15 “girer girmez” ile {shared['code']} “kapatmaksızın” aynı cümlede. "
        f"Sınırlar ve anahtarlar aynı mı? {mark(shared['units_same'])}. "
        f"İkisi de “koşuyor” adresi ve kaynak yoluyla uyuşuyor mu? {mark(shared['agreement']['joint'])}.","",
        "## Ek, kök ve çatı","",
        f"Hizalanan {inventory['aligned']}/24. P342 aday havuzuyla aynı {inventory['archive_same']}/24. "
        f"Eski CONV_MADAN anahtarı mevcut {inventory['original_present']}/24. "
        f"Teknik CONV_MAKSIZIN anahtarı mevcut {inventory['technical_present']}/24. "
        f"Başın kaynak anahtarı mevcut {inventory['head_present']}/24.","",
        f"K13.6 bütün zarf-fiil yollarını {last['all_converbs']}/24 konumda destekledi. "
        f"Süzmede kaybolan zarf-fiil yolu sayısı {last['lost']}. "
        f"Arşivdeki kök tercihi {last['preferred']}/{last['preference_n']} konumda uyumlu kümede, "
        f"{last['unique_preferred']} konumda tek kaldı.","",
        "| Sözcük | Teknik yol uyumlu | Uyumlu yol sayısı | Kök tercihi kümede | Kök tercihi tek |",
        "|---|---:|---:|---:|---:|"]
    for r in res["rows"]:
        q=r["question"]
        if q["action"]!="full_path":
            b=r["modes"]["joint"]
            lines.append(f"| {q['raw']} | {mark(b['technical'])} | {len(b['compatible'])} | "
                         f"{mark(b['preferred'])} | {mark(b['unique_preferred'])} |")
    lines+=["","“Kıpırdanmaksızın” için P414’te dönüşlü yorum önerildi. P21’de yalnız edilgen etiketli "
        "zarf-fiil yolu var. Bu konum 23 kök tercihi sayımına dahil edilmedi. “Kapatmaksızın” ile "
        "“gözetmeksizin” için tercih edilen kökün kümede kalması tekil seçimi kanıtlamaz.","",
        "## Ayrı tasarımlar","",
        "| Kod | Yapı | Beklenen | Son karar | Gerekli ek yolu var | Uyum |","|---|---|---|---|---|---|"]
    for d in res["design"]:
        q=d["question"]
        v=d["modes"]["joint"]
        lines.append(f"| {d['code']} | {q['label']} | {q['head'] or '—'} | {word(v)} | "
                     f"{mark(d['available'])} | {mark(v['match'])} |")
    lines+=["",f"Fazladan tasarım bağları · {names(ctl['joint']['false_links'])}. "
            f"Beklenen konum dışındaki ek iz sayısı {len(res['extra'])}.","",
            "P21, etiketler ve üretim davranışı değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
            "[96 karşılaştırma](inceleme.tsv) · [İzler](izler.jsonl) · [Bağlar](karsilastirma.json) · "
            "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
