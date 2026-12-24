"""Hedefle yüklem bağlantısını birbirinden bağımsız raporla."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import table
from .bag import path


def name(k):
    return {"NOUN":"ad","ADJ":"sıfat-fiil"}.get(path(k).end,path(k).end)


def status(s):
    return "uydu" if s=="True" else "uymadı"


def notes(out):
    targets=table(out/"takdirde_3.tsv")
    steps=table(out/"sayi_ve_yuklem.tsv")
    lines=["# P551 · Yüklem bağlantıları","",
        "Koşul ile yüklem arasındaki bağlar ajan taslağıdır. Kaynak yoluyla uyum, sözcüğün adayları "
        "arasında kayıtlı çekimin bulunmasıdır. Yüklemin tek bir çözümlemesi seçilmedi."]
    for w in targets:
        lines+=["",f"## {w['phrase']} · {w['address']}","",w["context"],"",
            f"- Hedefte P550 {name(w['P550'])}, P551 {name(w['selected'])}, kaynak {name(w['gold'])}.",
            f"- P550 dayanağı “{w['old_predicate'] or '—'}” ({w['old_address'] or '—'}).",
            f"- Beklenen “{w['expected']}” ({w['expected_address']}), bulunan “{w['predicate'] or '—'}” "
            f"({w['actual_address'] or '—'}).",
            f"- {w['reason']}. Çekimli yol sayısı {w['finite_count']}. Kaynak yolu {status(w['path_ok'])}.",
            f"- Öbek {status(w['span_ok'])}, sınır {status(w['boundary_ok'])}, yüklem konumu {status(w['anchor_ok'])}."]
        if w["number"]:
            lines.append(f"- Sayı dizisi “{w['number']}”, miktar adı “{w['unit'] or '—'}”.")
        lines+=["","| Konum | Sözcük | İşlem | Çekimli yol | Kaynak etiketi |",
                "|---|---|---|---:|---|"]
        for s in steps:
            if s["target"]==w["address"]:
                lines.append(f"| {s['address']} | {s['raw']} | {s['action']} | {s['finite']} | {s['source_tag']} |")
    lines+=["","## Ayrı izlenen dört uyuşmazlık","",
        "Üç niteleme ve bir kök–sayı–iyelik uyuşmazlığı koşul kuralının dışındadır. Kaynaklar değişmedi."]
    for w in table(out/"ayri_4.tsv"):
        lines+=["",f"### {w['phrase']} · {w['address']}","",w["context"],"",
             f"- P550 {name(w['P550'])}, P551 {name(w['selected'])}, kaynak {name(w['gold'])}.",
             f"- {w['reason']}.",f"- Öneri `{w['selected']}`",f"- Kaynak `{w['gold']}`"]
    atomic(out/"BAGLANTILAR.md","\n".join(lines)+"\n")


def report(result,out):
    notes(out)
    ctl=result["controls"]
    links=ctl["links"]
    s=ctl["all"]
    pv=result["panel"]
    p=pv["all"]
    lines=["# P551 · Sayı öbeği ve yüklem","",
        f"Yüklem konumu P550’de {links['old_ok']}/3, P551’de {links['anchor_ok']}/3. "
        f"Yeni doğru bağ {links['gained']}, kaybedilen bağ {links['lost']}.",
        f"Hedef çözümlemesi {links['target_ok']}/3. Sınır, sayı öbeği ve yüklem yolu da uyduğunda "
        f"birlikte eşleşen {links['both']}/3.",
        f"Önceki kontrol eşleşmelerinden {s['exact']}/142 korundu. Toplam {s['after']}/146. "
        f"İki başlangıçta birden korunan panel eşleşmesi {pv['both_exact']}/489.","",
        "## Üç koşul","",
        "| Öbek | P550 dayanağı | P551 dayanağı | Beklenen | Kaynak yolu | Hedef |",
        "|---|---|---|---|---|---|"]
    for w in table(out/"takdirde_3.tsv"):
        lines.append(f"| {w['phrase']} | {w['old_predicate'] or '—'} | {w['predicate'] or '—'} | "
          f"{w['expected']} | {status(w['path_ok'])} | {status(w['target_ok'])} |")
    lines+=["",f"Sınır {links['boundary_ok']}/3, bağa ait çekimli yol {links['path_ok']}/3. "
        f"Sayı ve miktar adı denetimi {links['span_ok']}/3. İki örnekte sayı öbeği beklenmiyor.",
        "Yüklem hedefleri dilsel inceleme taslağıdır. Kaynakla uyum için aynı konumda aynı yüzey ve "
        "kip ile kişiyi birlikte taşıyan adaylar arasında kaynak yolu aranır. "
        "“Yüz” için sayı öbeğindeki görev ile kaynakta görülen ad etiketi ayrıca incelenebilir.","",
        "## P543 A ayrılmış TRAIN kayıtları","",
        "| Grup | Konum | P550 | P551 | Korunan | Kazanım | Kayıp |","|---|---:|---:|---:|---:|---:|---:|"]
    for label,k in (("Koşul","main"),("Ayrı uyuşmazlık","separate"),("Diğer","other"),("Toplam","all")):
        g=ctl[k]
        lines.append(f"| {label} | {g['n']} | {g['before']} | {g['after']} | {g['exact']} | {g['gain']} | {g['loss']} |")
    lines+=["","Üç koşul 142 korumanın içindedir. İlk P543 A seçimiyle eşleşen kaynak sayısı "
        f"{s['P543_A']}/146. İlk seçime göre {s['base_gain']} kazanım ve {s['base_loss']} kayıp var.",
        "- Koşul dışındaki seçim değişiklikleri · "+(", ".join(ctl["outside_changes"]) or "yok"),
        "- P550’ye göre kayıplar · "+(", ".join(ctl["losses"]) or "yok"),
        "- P550’ye göre kazanımlar · "+(", ".join(ctl["gains"]) or "yok"),"",
        "## P185 tabanlı geliştirme paneli","",
        "| Panel | Konum | P550 | P551 | Öncekinden korunan | Baştan korunan | Baştan eşleşen |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for label,k in (("DEV","DEV"),("P225 web","P225"),("Toplam","all"),("Aday eksikleri (dahil)","absent")):
        v=pv[k]
        lines.append(f"| {label} | {v['n']} | {v['before']} | {v['after']} | {v['exact']} | {v['cold_exact']} | {v['cold_hits']} |")
    lines+=["",f"Koruma, önceki doğru anahtarla birlikte fiziksel kimlik dizisinin aynı kalmasını gerektirir. "
        f"En az bir başlangıçta farklılaşan konum sayısı {len(pv['changes'])}/515. "
        f"Önceki seçimden devam eden kolda {p['gain']} kazanım ve {p['loss']} kayıp var.",
        "Doğru adayın eksik olduğu 15 konum seçici hatası sayılmaz. Kümeler ayrı raporlanır. "
        "Bu bir geliştirme ve gerileme denetimidir. Eğitim, A2 kalibrasyonu, üretime aktarım ve kapalı TEST kullanımı yok.","",
        "[Bağlantı notları](BAGLANTILAR.md) · [Üç koşul](takdirde_3.tsv) · [Sayı ve yüklem adımları](sayi_ve_yuklem.tsv) · "
        "[Dört uyuşmazlık](ayri_4.tsv) · [Kontrol](kontrol_146.tsv) · [Panel](panel_515.tsv) · "
        "[Ölçümler](sonuclar.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
