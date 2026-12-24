"""İlişki, kaynak yolu ve aday eksikleri ayrı raporlanır."""


def report(result):
    t = result["totals"]
    full = t["main"]["full"]
    focus = next(r for r in result["rows"] if r["group"]=="açık")
    v = focus["full"]
    lines = ["# P478 · Uzak eylem bağı","",
        f"**{full['match']}/22 ana ilişki.** P470’e göre {len(full['won'])} kazanım ve {len(full['lost'])} kayıp. "
        f"K13.3 içinde {t['k13']['full']['match']}/8 uyum.","",
        "| Koşul | Uyum | Fark | Erteleme | Tercih ve bağ | Kaynak ve bağ | Tek yol ve bağ |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for mode,label in (("old","P470"),("local","Virgüllü uzak tarama"),("full","Öbek denetimiyle")):
        c = t["main"][mode]
        lines.append(f"| {label} | {c['match']} | {c['conflict']} | {c['deferred']} | "
                     f"{c['preferred']} | {c['source_pair']} | {c['unique']} |")
    lines.extend(["","## Hiçbir şey düşünmeden … dans ediyordu","",
        f"{focus['position']} için beklenen baş {focus['anchor']}, bulunan {v['head'] or 'yok'}. "
        f"{v['reason']}. Bağ {'uydu' if v['match'] else 'açık kaldı'}. "
        f"Bağla birlikte ajan tercihi {'var' if v['preferred'] else 'yok'}, "
        f"kaynak yolu {'var' if v['source_pair'] else 'yok'}. Kaynaktaki eylem adı ve ajan taslağındaki "
        "zarf-fiil farklıdır. Kaynak etiketi değiştirilmedi.","",
        f"İki K13.5 kontrolünde {t['other']['full']['match']}/2 uyum. Ana cümlelerde hedef dışında "
        f"{t['changed']} değişiklik. Ek {t['probes']} biçimde {t['probe_links']} uzak bağ önerisi. "
        f"{len(result['checks'])} yapay sınama geçti.","","## Ayrı aday denetimi","",
        f"İki dayanakta {t['missing_heads']} boş aday kümesi ve dört çatı örneğinde {t['missing_paths']} "
        "eksik tercih yolu gözlendi. Altı konum ana puana katılmadı.",""])
    for g in result["comparison"]["gaps"]:
        state = "eksik" if g["missing"] else "mevcut"
        lines.append(f"- {g['position']} “{g['raw']}” · {g['kind']} · “{g['token']}” · {g['candidates']} aday · {state}")
    lines.extend(["","Önceden incelenmiş TRAIN kayıtları ve ajan taslakları kullanıldı. Bağımsız ölçüm, "
        "eğitim, kalibrasyon, kapalı TEST ve üretime aktarım yok.","",
        "[Ana grup](inceleme.tsv) · [Kontroller](kontroller.tsv) · [Açık](acik.tsv) · [Ek biçimler](ek_oneriler.tsv) · "
        "[Aday denetimi](aday_eksikleri.tsv) · [Karşılaştırma](karsilastirma.json) · [Sınamalar](kontroller.json) · "
        "[Sonuç](result.json) · [Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
