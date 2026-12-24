"""P557 · Üç ayrı ölçüm. Aday kapsamı, taslak sözdizimsel bağ ve eski kararların korunması."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import table

def details(out,rows):
    lines=["# P557 · Eylem adları ve yüklem izleri","",
        "Beklentiler önceden yazılmış ajan taslağıdır. Ek yolları P435 kaydıyla karşılaştırıldı."]
    for w in rows:
        lines+=["",f"## {w['raw']} {w['spelling']} · {w['address']}","",w["context"],"",
            f"- Kaynak adayı · `{w['reference']}`",
            f"- Geçerli yol sayısı {w['candidate_count']}, olası iyelikler {w['possible_owners'] or 'yok'}.",
            f"- Önceki bağ “{w['previous'] or '—'}”, taslak “{w['expected'] or '—'}”, "
            f"yeni bağ “{w['predicted'] or '—'}”.",
            f"- {w['note']} {w['reason']}. Beklenen konumda {w['coverage']}."]
    atomic(out/"BAGLANTILAR.md","\n".join(lines)+"\n")


def listing(seq):
    return ", ".join(seq) or "yok"


def report(result,out):
    rows=table(out/"bag_42.tsv")
    details(out,rows)
    a=result["action"]
    m=a["metrics"]
    p=result["replay"]
    old=next(w for w in rows if w["previous_status"]=="uyuşmazlık")
    lines=["# P557 · Eylem adı, çoğul, iyelik ve yüklem","",
        f"Tam kaynak adayı {m['found']}/42. Açık yüklem beklenen 37 örnekte konum {m['position']}/37, "
        f"aynı konumda tam çekim yolu {m['exact']}/37. Beklenen erteleme {m['held']}/5.",
        f"Önceki 16 açık kayıtta {m['gap_position']}/{m['gap_links']} yüklem konumu, "
        f"{m['gap_exact']}/{m['gap_links']} kaynak yolu, {m['gap_hold']}/{16-m['gap_links']} erteleme.",
        f"Önceki seçimler {p['known']}/22, kazanım {p['gains']}/17, kontrol {p['control']}/142, "
        f"panel {p['panel']}/489.","","## Türetim ve iyelik","",
        "| Grup | Konum | Kaynak yolu var | Tek yol | Beklenen yüklem | Konum ve çekim |",
        "|---|---:|---:|---:|---:|---:|"]
    for group in ("doğrudan","çoğul","ad kökünden","iyeliksiz"):
        subset=[w for w in rows if w["group"]==group]
        def n(k):
            return sum(w[k]=="True" for w in subset)
        lines.append(f"| {group} | {len(subset)} | {n('source_found')} | {n('one_path')} | "
                     f"{sum(bool(w['expected_address'])for w in subset)} | {n('full_match')} |")
    lines+=["",f"İyelikli 41 örnekte etkin yol {m['active']}/41. Kaynakla uyumlu tek sayı {m['number']}/41, "
        f"tek iyelik {m['owner']}/41. Birden çok iyelik okuması olan konum sayısı {m['ambiguous']}. "
        f"Yalnız bir tam kök ve türetim dizisi {m['one_base']}/42.",
        "“Çakışma” için iyelikli dal "+("kapalı kaldı." if m["bare_held"] else "açıldı."),
        "Yüklem kişisiyle iyelik kişisinin farklı olması durumunda aday elenmedi.","",
        "## Yüklem bağlantısı","",
        f"- Taslak konum ve çekim uyumu P556’da {m['old_expected']}/37, P557’de {m['exact']}/37. "
        f"Önceki ortak eşleşmelerden {m['old_expected_retained']} tanesi kaldı.",
        f"- Hem hedefin kaynak yolu hem yüklemin konumu ve kaynak yolu {m['joint']}/37. "
        f"Yüklemde tek çekim yoluyla eşleşme {m['unique']}/37.",
        f"- P556’nın 25 eski bağlantısından birinci sırada kalan {m['primary']}/25. "
        f"Yalnız alternatif olarak saklanan {m['alternative']}.",
        "- Birinci sıradan çıkan önceki bağlar · "+listing(m["lost"]),
        "- Alternatif olarak da bulunmayan önceki bağlar · "+listing(m["absent"]),
        "- Beklenen açık yüklem ve tam yol birlikte sağlanmayanlar · "+listing(m["remaining"]),"",
        f"Önceki uyuşmazlık “{old['raw']} {old['spelling']}” konumunda. Önceki yüklem “{old['previous']}”. "
        f"Yeni karar · {old['reason']}. "
        +("Eski konumda kaynak yolu mevcut." if m["conflict_available"] else "Eski konumda kaynak yolu adaylarda bulunmadı."),
        "Başlıkta erteleme ile eksik adayın giderilmesi ayrı değerlendirilir.","",
        "### Beklenen 37 konumun aday kapsamı",""]
    lines.extend(f"- {name} · {count}" for name,count in sorted(m["coverage"].items()))
    lines+=["","## Koruma","",
        f"Diğer 67 bağlamda {a['other_active']} etkin eylem adı ve {a['other_proposed']} bağ önerisi. "
        f"Önceki 22 örnekle yeni dalın kesişimi {p['overlap']}. "
        f"Önceki 515 panel kararından {p['all_panel']} tanesinde her iki başlangıcın anahtarı ve ID dizisi aynı.",
        "Bu deney bağ önerilerini ayrı tutar. A3 veya A2 kararı değiştirilmez. "
        "Koşulun kapsamı için kullanılan beklentiler ajan taslağıdır. "
        "Kaynak yolunun bulunması tek aday seçildiği anlamına gelmez. Bağımsız genelleme ölçülmedi.","",
        "[42 bağ](bag_42.tsv) · [Yollar](ek_yollari.tsv) · [16 açık](acik_16.tsv) · "
        "[Önceki uyuşmazlık](uyusmazlik_1.tsv) · [25 eski bağ](koruma_25.tsv) · [67 karşılaştırma](diger_67.tsv) · "
        "[Ayrıntılar](BAGLANTILAR.md) · [22 seçim](koruma_22.tsv) · [17 kazanım](koruma_17.tsv) · "
        "[Kontrol](kontrol_146.tsv) · [Panel](panel_515.tsv) · [Sonuç](sonuclar.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
