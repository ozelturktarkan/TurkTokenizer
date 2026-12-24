"""Deney ve önceki kayıtlar farklı paydalarda tutulur."""


def report(result):
    totals = result["totals"]
    main,ctrl,prior = totals["main"],totals["control"],totals["previous"]
    lines = [
        "# P469 · Ayrılma, zaman ve koşul","",
        f"**{main['match']}/22 görev, yakın bağ ve eylem birlikte uyumlu.** "
        f"Görev {main['role']}/22, yakın bağla {main['local']}/22. "
        f"{main['conflict']} uyuşmazlık, {main['deferred']} erteleme.","",
        "## Dallar","",
        "| Dal | Görev | Yakın bağ | Eylem de uydu | Yol destekli | Tercih | Tek yol | Uyuşmazlık | Erteleme |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for code,name in zip(("K13.1","K13.2","K13.3","K13.4"),("Zaman","Kaynak","Atlanan iş","Ön koşul")):
        v = totals["branches"][code]
        lines.append(f"| {code} {name} | {v['role']}/{v['total']} | {v['local']} | {v['match']} | "
                     f"{v['supported']} | {v['preferred_pair']}/{v['eligible']} | {v['unique']} | "
                     f"{v['conflict']} | {v['deferred']} |")
    lines.extend(["",
        "Zaman dalında yakın bağ “önce”dir. Tam uyum için öbeğin kayıtlı eylemlerinden biri de bulunmalı. "
        "Birden fazla yüklemin tümünü çözme ölçülmedi. Tercihin paydası o fiziksel yolun bulunduğu konumlardır.","",
        "## Ayrı kontroller","",
        f"K13.5 kalıplarında tam uyum {ctrl['match']}/2. Hedef dışında {totals['extra']} öneri. "
        f"Yapay sınama sayısı {len(result['checks'])}.","",
        f"P468’de 73 uyumun {prior['kept']} tanesi korundu, {prior['unchanged']} iz aynen kaldı. "
        f"37 uyuşmazlığın {prior['fixed']}, 42 ertelemenin {prior['resolved']} tanesi eşleşti. "
        f"Toplam {prior['matched']}/152 bağ, {prior['supported']} yol destekli bağ. "
        f"Gerileme {len(prior['regressions'])}. Değişen ve uyuşmayan {len(prior['changed_wrong'])} konum. "
        f"Değişmeyen ad yüklemi kontrolü {prior['controls_same']}/1. Ek değişim {len(prior['extra_changed'])}.","",
        "Önceden görülen TRAIN ve ajan taslaklarıdır. Anlam ve gerçekleşme için bağımsız doğrulama yok. "
        "P21, etiketler ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
        "[Ana tablo](inceleme.tsv) · [Kalıplar](kontroller.tsv) · [Dallar](dallar.tsv) · [P468](p468.tsv) · "
        "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
        "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
