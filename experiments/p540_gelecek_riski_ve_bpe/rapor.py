"""P540 karşılaştırma raporu. Senaryo maliyetini gerçek kabulden ayrı göster."""
from .bag import MODES, BASE, POLICIES
from .hazirla import PARTS, OUTPUTS


def num(x):
    return f"{x:,}".replace(",",".")


def pct(x):
    return "—" if x is None else "%"+f"{x:.2f}".replace(".",",")


def report(summary,out):
    data=summary["review"]
    mx={(r["scope"],r["mode"]):r for r in summary["groups"]+summary["branches"]}
    modes={r["mode"]:r for r in summary["breakdown"]}
    er={(r["scope"],r["mode"],r["policy"]):r for r in data["scenarios"]}
    main=modes["ek40"]
    total=summary["totals"]
    raw=er["ana","ek40","yok"]
    names=dict(ek39="P539",dar40="Dar",ek40="Ortak",genis40="Geniş")
    lines=["# P540 · Gelecek zamanı, sıfat-fiil ve erteleme maliyeti","",
        f"Ortak koşulda **{num(main['total'])} / 7.632 eşleşme** var. Uyum {pct(raw['agreement_pct'])}. "
        f"6.981 eski eşleşmenin {num(main['retained'])} tanesi korundu. "
        f"{main['fixed']} kazanım, {main['lost']} kayıp, {main['wrong_again']} farklı yanlışa geçiş ve "
        f"{main['outside_changed']} odak dışı değişim var. 1.040 odak konumunda {main['focus_open']} uyuşmazlık kaldı.",
        "",f"{num(total['sentences'])} cümle ve {num(total['eligible'])} uygun TRAIN konumu yeniden karşılaştırıldı. "
        "Bu ölçüm kaynak uyumunu gösterir. Fiili A2 kabulü, A3 puanı veya BPE kullanım oranı ölçülmedi.",
        "","[Kayıplar](kayiplar.tsv) · [Kazanımlar](kazanimlar.tsv) · [Odak dışı](odak_disi_degisimler.tsv) · "
        "[1.040 yol](aday_denetimi_1040.tsv) · [Erteleme](erteleme.tsv) · [Erteleme adresleri](erteleme_adresleri.tsv)",
        "","## Koruma ve yeni öneriler","",
        "| Koşul | Korunan | Kayıp | Kazanım | Farklı yanlış | Toplam | Odak dışı değişim | Eski sayaçlar aynı |",
        "|---|---:|---:|---:|---:|---:|---:|---|"]
    for k,q in modes.items():
        lines.append(f"| {names[k]} | {num(q['retained'])} | {q['lost']} | {q['fixed']} | {q['wrong_again']} | "
                     f"{num(q['total'])} | {q['outside_changed']} | {'Evet' if q['guards_equal'] else 'Hayır'} |")
    candidates=[names[k] for k in MODES[1:] if modes[k]["clean_gain"]]
    lines.extend(["",("Kayıpsız ek eşleşme ölçütünü geçen koşullar arasında "+" ve ".join(candidates)+" var."
                   if candidates else "Kayıpsız ek eşleşme ölçütünü geçen yeni koşul yok. P539 karşılaştırma olarak korunuyor."),
        "Bu ölçüt eski eşleşme kaybı, farklı yanlışa geçiş, puan dışı değişiklik, yeni seçici zararı veya kontrol sayacı değişimi olmadan kazanım ister. Otomatik aktarım yok.",
        "","## Dört grubun kaynak eşleşmeleri","",
        "| Grup | Konum | P539 | Dar | Ortak | Geniş |","|---|---:|---:|---:|---:|---:|"])
    for g in (*PARTS,"odak","sabit koruma"):
        lines.append(f"| {g.capitalize()} | {num(mx[g,BASE]['n'])} | "+
                     " | ".join(num(mx[g,k]["single_hit"]) for k in MODES)+" |")
    lines.extend(["",f"Başlangıçta güçlü niteleme kanıtına rağmen farklı bir kaynak rolü bulunan {data['source_review']} "
                  "konum [ayrı incelemeye](kaynak_incelemesi.tsv) ayrıldı. Bunlar otomatik inceleme işaretleridir. Kaynaklar ve paydalar değişmedi.",
                  "","## BPE’ye dönüş varsayımı","",
                  "Her satır aynı koşulun ertelemesiz önerilerine göre değerlendirilir. Ertelenen uyuşmazlığa düzeltme puanı verilmez. "
                  "Eski koruma sütunu P539’daki 6.981 eşleşmeden hem korunup hem ertelenmeyenleri sayar. "
                  "Son sütundaki payda 7.632’de sabittir. Sıfır paydada çizgi kullanılır.","",
                  "| Koşul | Erteleme | Ertelenen eşleşme | Ertelenen uyuşmazlık | Puan dışı erteleme | Eski koruma | Kalan eşleşme | Kalan uyuşmazlık | Uyum | Kapsam | Eşleşme / 7.632 |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for k in MODES:
        for policy in POLICIES:
            v=er["ana",k,policy]
            lines.append(f"| {names[k]} | {policy} | {v['held_correct']} | {v['held_wrong']} | "
                         f"{v['held_gap']+v['held_unknown']} | {num(v['protected_kept'])} | {num(v['correct'])} | "
                         f"{v['wrong']} | {pct(v['agreement_pct'])} | {pct(v['coverage_pct'])} | {pct(v['raw_correct_pct'])} |")
    lines.extend(["","### Ortak koşulda ertelemenin maliyeti",""])
    for p in POLICIES[1:]:
        v=er["ana","ek40",p]
        focal=er["odak","ek40",p]
        cost=(f"{v['held_correct']/v['held_wrong']:.2f}".replace(".",",")+" eşleşme / uyuşmazlık" if v["held_wrong"]
              else "Ertelenen puanlanabilir uyuşmazlık yok")
        lines.append(f"- **{p.capitalize()}** ile odaktaki uyuşmazlıkların {pct(focal['wrong_capture_pct'])} kadarı "
                     f"erteleniyor. {v['protected_held']} eski eşleşme ve {v['fixed_held']} yeni kazanım dışarıda kalıyor. {cost}.")
    lines.extend(["","| Ortak koşul | Erteleme | Kalan seçim | Eşleşme | Uyuşmazlık | Uyum | Kapsam |",
                  "|---|---|---:|---:|---:|---:|---:|"])
    for scope in ("odak","çok aday","tek aday"):
        for p in POLICIES:
            v=er[scope,"ek40",p]
            lines.append(f"| {scope} | {p} | {num(v['kept_scored'])} | {num(v['correct'])} | "
                         f"{v['wrong']} | {pct(v['agreement_pct'])} | {pct(v['coverage_pct'])} |")
    lines.extend(["","Üç politika iç içedir. Sayıları toplanmaz. Karşı kanıtta tek güçlü rakip, çatışmada ayrıca "
                  "yarışan okumalar veya kişi uyuşmazlığı, zayıf bağda ayrıca düşük destekli yol ve sözlük belirsizliği izlenir. "
                  "K16.2’de üç kaynak adayı eksiği puan dışıdır. 152 çoklu öneri ayrı tutulur.",
                  "","## Ortak koşulda tam tarama","",
                  "| Kapsam | Konum | P539 eşleşme | Eşleşme | Uyuşmazlık | Değişim | Çelişki | Sessiz |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for g in ("tümü","ana","K16.2","K02.2","K04.2","K15.3","diğer","önceki açık","ek açık",
              "aday eksiği","çoklu kontrol","önceki odak","önceki kazanım","kaynak şüphesi","yeni kaynak yorumu"):
        z=mx[g,"ek40"]
        lines.append(f"| {g} | {num(z['n'])} | {num(mx[g,BASE]['single_hit'])} | {num(z['single_hit'])} | "
                     f"{z['wrong_single']} | {z['changed']} | {z['conflict']} | {num(z['silent'])} |")
    lines.extend(["","Eski sayaçlar önceki kayıpları da içerir. Kontrol grupları kesişebilir.","",
                  "| Koşul | Kişi kaybı / 1.834 | Zarf kaybı / 41 | Risk / 257 | Eşleşme / 17 |",
                  "|---|---:|---:|---:|---:|"])
    for k,g in summary["protection"].items():
        lines.append(f"| {names[k]} | {g['person_loss']} | {g['adv_loss']} | {g['panel_risk']} | {g['union_fixed']} |")
    lines.extend(["",f"Koşu `{out.name}` içinde {len(summary['checks'])} yapay sınama geçti. "
                  f"Tarama {summary['scan_seconds']:.1f} saniye, ölçüm {summary['review_seconds']:.1f} saniye sürdü.",
                  "Tekrarlı TRAIN verisidir. Bağımsız doğruluk iddiası yok. Eğitim, kalibrasyon, etiket değişikliği, "
                  "üretime aktarım ve gerçek BPE kodlaması yapılmadı.","","## Koşu dosyaları",""])
    lines.extend(f"- [{f}]({f})" for f in (*OUTPUTS,"receipt.json") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
