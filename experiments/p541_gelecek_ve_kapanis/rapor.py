"""Kullanıcının tek koşusu için karar karşılaştırması ve kapanış bağlantıları."""
from .bag import BASE, MODES
from .hazirla import OUTPUTS,PARTS
from .kapanis import num


def pct(n,d):
    return "—" if not d else ("%"+f"{100*n/d:.2f}".replace(".",","))


def report(summary,out):
    mx={(z["scope"],z["mode"]):z for z in summary["groups"]+summary["branches"]}
    view=summary["review"]
    stats={z["mode"]:z for z in summary["breakdown"]}
    joint=stats["ek41"]
    ref=summary["closure"]["recommended"]
    lines=["# P541 · 146 kararda baş, yüklem ve kaynak incelemesi","",
        f"Ortak koşulda **{num(joint['total'])} / 7.632 eşleşme** ve {joint['open']} uyuşmazlık var. "
        f"6.981 eşleşmenin {num(joint['retained'])} tanesi korundu. "
        f"{joint['fixed']} kazanım, {joint['lost']} kayıp ve {joint['wrong_again']} farklı uyuşmazlığa geçiş var. "
        f"Odak dışı değişim sayısı {joint['outside_changed']}.",
        "",f"Genel kapanış tamamlandı. Sonraki karşılaştırma için öneri **{ref}**. "
        "Bu kayıt üretime aktarılmadı. A1, A2 veya A3 eğitimi yapılmadı.",
        "","[Genel kapanış](KAPANIS.md) · [146 karar](yol_146.tsv) · [Kayıplar](kayiplar.tsv) · "
        "[Kazanımlar](kazanimlar.tsv) · [100 işaret](kaynak_incelemesi.tsv) · [Kontrol](karsilastirma_894.tsv)",
        "","## P539’a göre tek öneriler","",
        "| Koşul | Korunan | Kayıp | Kazanım | Farklı yanlış | Net | Toplam | Uyum | K16.2 / 1.040 | Odak dışı değişim |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m in MODES:
        q=stats[m]
        lines.append(f"| {m} | {num(q['retained'])} | {q['lost']} | {q['fixed']} | {q['wrong_again']} | "
                     f"{q['net']:+d} | {num(q['total'])} | {pct(q['total'],7632)} | {1040-q['active_open']} | {q['outside_changed']} |")
    lines.extend(["","P539 ortak yolunu ek39, P540 ortak yolunu ek40 gösterir. P541’de dar41, ek41 ve genis41 aynı "
        "değişiklikleri farklı kanıt düzeyleriyle sınar. Kapanış önerisi yalnız önceden belirlenen ek41 koşulunu "
        "ek39 ile karşılaştırır. Ek eşleşme, sıfır kayıp, sıfır farklı yanlış, sıfır yeni seçici zararı, odak dışı "
        "değişiklik olmaması ve eski kontrol sayaçlarının korunması birlikte aranır.",
        "","## Dört grubun eşleşmeleri","","| Grup | Adres | "+" | ".join(MODES)+" |","|---|---:|---:|---:|---:|---:|---:|"])
    for group in (*PARTS,"odak","karşılaştırma","puanlı gelecek","odak dışı koruma"):
        lines.append(f"| {group} | {num(mx[group,BASE]['n'])} | "+
                     " | ".join(num(mx[group,m]["single_hit"]) for m in MODES)+" |")
    lines.extend(["| Pencere başına eşit ağırlık | 144 | "+" | ".join(
        f"{stats[m]['per_window_hits']:g}".replace(".",",") for m in MODES)+" |","",
        f"P540’ın 40 kaybından {joint['avoided']} tanesinde P539 eşleşmesi korundu. Beş P540 kazanımının "
        f"{joint['kept_gains']} tanesi kaldı. Aynı pencere iki kez geçtiğinde son satır her kayda yarım ağırlık verir. "
        "Pencereler aynı cümlenin veya belgenin tekrarı olarak kabul edilmedi.",
        "","## Komşu kanıtları","","İşaretler örtüşebilir. Çokluk ve geniş zaman çakışması, aynı komşunun iki olası çözümlemesidir.",
        "","| Grup | Ad ve fiil veya niteleyici ve fiil | Çokluk ve geniş zaman | Zamir veya soru | İlişki adı | Açık baş | Dolaylı soru |",
        "|---|---:|---:|---:|---:|---:|---:|"])
    for g in PARTS:
        w=view["witnesses"][g]
        lines.append(f"| {g} | "+" | ".join(str(w[k]) for k in
                     ("ambiguous_predicate","plural_aor","pronoun_head","relational_head","anchored","indirect"))+" |")
    lines.extend(["","## Tür ve kök sınırı","",
        "İlk üç grupta P539 ile P540 yolları, son grupta P539 ile kaynak yolu karşılaştırılır.",
        "","| Grup | Kök veya başlangıç türü | Aynı ek adları, farklı tür | Ek dizisi |","|---|---:|---:|---:|"])
    for g in PARTS:
        z=view["differences"][g]
        lines.append(f"| {g} | "+" | ".join(str(z.get(t,0)) for t in
                     ("kök veya başlangıç türü","aynı ek adları, farklı tür","ek dizisi"))+" |")
    lines.extend(["",f"100 inceleme kaydının {view['source_derivation']} tanesinde her iki yol nitelemeyle "
        "sonuçlanırken kök veya başlangıç türü ayrışıyor. “Güçlendirecek” için ad kökünden fiile geçiş bu grupta. "
        "Kaynak rolü dağılımı "+" · ".join(f"{k} {n}" for k,n in sorted(view['source_roles'].items()))+
        ". Kaynak şüphesi doğrulanmış etiket hatası sayılmadı.",
        "","## Aynı P540 işaretleriyle erteleme maliyeti","",
        "Her seçenek için aynı P539 yollarında kaydedilen P540 işaretleri kullanılır. "
        "Gerçek BPE kodlaması ve kabul kapısı çalıştırılmadı. Bir uyuşmazlığı ertelemek eşleşme sayılmaz.",
        "","| Koşul | Erteleme | Ertelenen eşleşme | Ertelenen uyuşmazlık | Bırakılan yeni kazanım | Kalan eşleşme | K16.2 uyum | Kapsam | Sabit 1.040 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|"])
    for z in view["signals"]:
        if z["scope"]!="puanlı gelecek" or z["mode"] not in (BASE,"ek41"):
            continue
        title={4:"yok",3:"karşı kanıt",2:"çatışma dahil",1:"zayıf bağ dahil"}[z["min_tier"]]
        lines.append(f"| {z['mode']} | {title} | {z['held_correct']} | {z['held_wrong']} | {z['held_new']} | "
                     f"{z['correct']} | {pct(z['correct'],z['kept'])} | {pct(z['kept'],z['n'])} | {pct(z['correct'],z['n'])} |")
    lines.extend(["","## Tam tarama ve yan etkiler","",
        "| Kapsam | Konum | P539 | P541 ortak | Tek uyuşmazlık | Değişim | Çelişki | Önerisiz |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for g in ("tümü","ana","K02.2","K04.2","K16.2","K15.3","diğer","aday eksiği","çoklu kontrol",
              "P539 odak","P539 kazanım","kaynak şüphesi","yeni kaynak yorumu"):
        z=mx[g,"ek41"]
        lines.append(f"| {g} | {num(z['n'])} | {num(mx[g,BASE]['single_hit'])} | {num(z['single_hit'])} | "
                     f"{z['wrong_single']} | {z['changed']} | {z['conflict']} | {num(z['silent'])} |")
    lines.extend(["",f"Koşu `{out.name}` içinde {len(summary['checks'])} yapay sınama geçti. "
                  f"Tarama {summary['scan_seconds']:.1f} saniye, ölçüm {summary['review_seconds']:.1f} saniye sürdü.",
                  "Tekrarlı TRAIN ölçümüdür. Bağımsız doğruluk ve dil modeli başarımı ölçülmedi.",
                  "","## Koşu dosyaları",""])
    lines.extend(f"- [{f}]({f})" for f in (*OUTPUTS,"receipt.json") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
