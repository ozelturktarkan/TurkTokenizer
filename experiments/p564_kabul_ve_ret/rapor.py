"""Yalnız kapanmış sayaçlardan sonuç üret."""
from .hazirla import ARMS,MODES,FILES

def n(v):
    return f"{v:,}".replace(",",".")

def pct(v):
    return "—" if v is None else ("%"+format(100*v,".3f")).replace(".",",")

def report(obj):
    ev=obj["evaluation"]
    c=ev["counts"]
    f=ev["limits"]
    lines=["# P564 · P185’in kabul kararlarının incelenmesi",""]
    for k in MODES:
        x=c["all"][k]
        lines.append(f"**{k.capitalize()}** · Kazanım {c['opportunity'][k]['correct']} / 66. "
                     f"Engellenen yanlış {c['veto'][k]['blocked']} / 110. "
                     f"{n(x['retained'])} / 21.975 doğru aynı kimliklerle korundu. "
                     f"{n(x['added_wrong'])} yeni yanlış ve {n(x['added_unknown'])} yeni belirsiz kabul var.")
        lines.append("")
    lines+=[f"66 fırsat içinde farklı P185 önerisi {f['other_proposal']}, korunan eski engel {f['prior_veto']}, "
            f"kalan yol ayrılığı {f['disagreement']}, aynı yolda incelenebilir konum {f['same_path']}. "
            "Gruplar bu sırayla ayrıldı. Son grupta ek kanıt aranır.",""]
    lines+=["Önce yeni yanlışlar ve kayıplar, ardından kazanımlar değerlendirilmeli. "
            "P185’in A3 önerisi sabit. Engellenen yanlış BPE’ye döner. Bu işlem doğru çözüm üretmez.",
            "","## 258 hedef","","| Konum grubu | Ölçülen | P185 | Dar | Bağlam |",
            "|---|---|---:|---:|---:|"]
    for label,group,what,field in (
        ("66 fırsat","opportunity","Doğru kabul","correct"),
        ("65 aday eksiği","absent","Yanlış kabul","wrong"),
        ("13 rakip aday","present","Yanlış kabul","wrong"),
        ("4 belirsiz","unknown","Belirsiz kabul","unknown"),
        ("110 eski yanlış","veto","BPE’ye dönen","blocked"),
        ("110 eski yanlış","veto","Kalan yanlış","wrong"),
        ("4.218 ortak ret","shared","Aynı kimlikle korunan","retained"),
        ("Hedefler dışında","outside","Kaybedilen doğru","lost"),
        ("Hedefler dışında","outside","Ek yanlış","added_wrong")):
        lines.append(f"| {label} | {what} | "+" | ".join(n(c[group][k][field]) for k in ARMS)+" |")
    lines+=["","## Tam yol geçişleri","",
            "| Küme | Kural | Yeni doğru | Kayıp | Net doğru | Yeni yanlış | Engellenen yanlış | Net yanlış | Yeni belirsiz |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for part in ("DEV","P225","all"):
        for k in MODES:
            t=c[part][k]
            lines.append(f"| {'Toplam' if part=='all' else part} | {k} | {n(t['gained'])} | {n(t['lost'])} | "
              f"{n(t['correct']-c[part]['P185']['correct'])} | {n(t['added_wrong'])} | {n(t['blocked'])} | "
              f"{n(t['wrong']-c[part]['P185']['wrong'])} | {n(t['added_unknown'])} |")
    lines+=["","## Uçtan uca kaydın yeniden sayımı","",
            "| Küme | Kural | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Doğru öneride ret | Bilinen kabullerde uyum |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for g,caption in (("DEV_full","DEV tam"),("P225_full","Web tam"),("P225_root","Web kök")):
        for k in ARMS:
            t=ev["levels"][g][k]
            values=[n(t[f]) if t[f] is not None else "—" for f in
                    ("correct","wrong","unknown","bpe","split","correct_rejected")]
            lines.append(f"| {caption} | {k} | "+" | ".join(values+[pct(t["agreement"])])+" |")
    lines+=["","23.478 DEV ve 4.972 P225 web konumu. Webde 3.148 tekil tam yol, 3.788 tekil kök var. "
        "Kök tablosu genel sayıya eklenmez. BPE sayıları belirsiz referansları da içerir.",
        "","## 515 kontrol adresi","",
        "| Kural | İlk 484 kabul korundu | 5 ek hedef kabul | 489 hedefte aynı kimlikler | Hedefte BPE | Hedefte yanlış | 26 açıktan doğru |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        a,b=c["original"][k],c["additional"][k]
        lines.append(f"| {k} | {a['same']} | {b['same']} | {c['panel'][k]['same']} | "
           f"{a['bpe']+b['bpe']} | {a['wrong']+b['wrong']} | {c['open'][k]['correct']} |")
    lines+=["",f"P546 bağlam kuralının ayrı öneri denetiminde {c['panel']['P185']['shadow']} / 489 tarihsel "
            "hedef anahtar ve kimlikleriyle eşleşti. Bu öneriler A2’ye aktarılmadı. "
            "Beş ek hedefi doğru kabul edebilmek için P185’in seçtiği yolun değişmesi gerekir.",
            "","258 hedefin 30’u panelle kesişir. 4.218 ortak ret, 21.975 doğru kabulün alt kümesidir. "
            "Bu gruplar tekrar eklenmedi. Sayılar geliştirme ve regresyon amaçlıdır. "
            "Eğitim, eşik araması, kapalı TEST ve otomatik model seçimi yok.",
            "","## Kayıtlar",""]
    for f in (*FILES,"receipt.json","run.log"):
        if f!="SONUC.md":
            lines.append(f"- [{f}]({f})")
    return "\n".join(lines)+"\n"
