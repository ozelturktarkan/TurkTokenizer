"""Türkçe koşu raporu. Başarı ve olumsuz sonuçlar aynı biçimde sunulur."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import GROUPS,table
from .bag import path


def text(value):
    return str(value).replace("|","/").replace("\n"," ")


def mark(key):
    p=path(key)
    if p.pos=="NOUN" and p.tags==("CASE_GEN",):
        return p.root+" + ilgi"
    return {"NOUN":"ad","ADJ":"sıfat-fiil"}.get(p.end,p.end)


def notes(out):
    rows=table(out/"hedef_27.tsv")
    lines=["# P549 · 27 konumun bağlamı","",
        "Bu dosya ajan taslağıdır. Bütün kaynak etiketleri korundu. Geniş okuma inceleme amaçlıdır. "
        "Dar öneri yalnız mevcut çiftteki türü değiştirebilir. Kök için önerilen yol ayrı incelenir."]
    for g in GROUPS:
        lines+=["","## "+g.capitalize()]
        for r in rows:
            lines+=["",f"### {r['address']} · {r['raw']}","",text(r["context"]),"",
                f"- İlk seçim {mark(r['first'])}, P548 {mark(r['previous'])}, kaynak {mark(r['gold'])}.",
                f"- Geniş okuma {mark(r['broad'])}, dar öneri {mark(r['selected'])}.",
                f"- {r['role'].capitalize()} · {r['basis']}. İşaretlenen sözcük veya öbek “{text(r['head']) or '—'}”."]
            if r["root_choice"]:
                lines.append(f"- Kök önerisi {mark(r['root_choice'])}. {r['root_basis']} · {text(r['root_link'])}.")
            if g=="kök":
                lines.append(f"- Önceki taslaktaki ad yolu {'mevcut' if r['root_present']=='True' else 'bulunamadı'}.")
            if r["previous_agent_note"]:
                lines.append("- P548 inceleme notu · "+text(r["previous_agent_note"]))
    atomic(out/"ETIKETLER.md","\n".join(lines)+"\n")


def report(result,out):
    notes(out)
    x=result["panel"]["all"]
    c=result["controls"]
    p=c["all"]
    y=result["roots"]
    z=result["peers"]
    m=result["main"]
    lines=["# P549 · Kök, niteleme, adlaşma ve yan cümle","",
        f"Önceki 489 eşleşmeden {x['exact']} tanesi aynı çözümleme ve kimliklerle korundu. "
        f"Önceki -DIK seçimini devralmadan {x['cold_exact']} eşleşme yeniden bulundu. P548’de bu sayı 488’di.",
        f"27 hedefte P548’e göre {m['prior']['gain']} kazanım ve {m['prior']['loss']} kayıp var. "
        f"146 kontrolde P543 A’ya göre {p['base']['gain']} kazanım ve {p['base']['loss']} kayıp var.",
        "**489 korundu.**" if result["preserves_489"] else "**Koruma hedefi karşılanmadı.**",
        "Otomatik değişiklik uygulanmadı.","","## Dört hedef grubu ve karşılaştırmalar","",
        "| Grup | Konum | İlk | P548 | Geniş | Dar | P548’e göre + | P548’e göre − | İlk seçime göre + | İlk seçime göre − |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def add(name,v):
        cols=[v[k]for k in ("n","first","previous","broad","selected")]
        cols.extend(v[k][j]for k in ("prior","base")for j in ("gain","loss"))
        lines.append("| "+name+" | "+" | ".join(map(str,cols))+" |")
    for g in GROUPS:
        add(g.capitalize(),result["groups"][g])
    add("Hedef toplamı",m)
    for k,label in (("all","P543 A tam çiftler"),("outside","Hedef dışı kontroller"),("NOUN","Kaynak ad"),("ADJ","Kaynak sıfat-fiil")):
        add(label,c[k])
    lines+=["","İlk seçim kök ve karşıt gruplarında P185, ana kayıp ve ana fırsat gruplarında P543 A. "
        "Geniş sütununda dilsel öneri, dar sütununda daha güçlü kanıt isteyen seçim kaynakla karşılaştırılır. "
        "Artı ve eksi sayıları dar seçimin değişimleridir. Bütün 27 kaynağın son türü ad. "
        "Bu seçilmiş grubun toplamı genelleme başarısı göstermez.",
        "","146 kontrolün 13’ü hedeflerle ortak. 133 hedef dışı kontrol ayrıca gösterildi. "
        "20 karşıt örnek 25 bağlantı kuruyor. Bu sayılar konum toplamına eklenmez.",
        "","## Kök ve karşıt etiketler","",
        f"Dört kök şüphesinin {y['present']} tanesinde taslaktaki ilgi ekli yol adaylar arasında. "
        f"Bağlam algoritması bunların {y['found']} tanesinde bu yolu ayrıca önerdi. "
        "Kök önerileri dar seçimde uygulanmadı.",
        "","Karşıt kaynak etiketleriyle ilişkili bağlantılar aşağıda. Aynı destek iki etiketin de hatalı olduğunu göstermez."]
    for direction in ("aynı yön","farklı yön","belirsiz"):
        lines.append(f"- {direction.capitalize()} · {z['directions'].get(direction,0)} bağlantı")
    lines+=["","## 515 panel konumu","",
        "| Grup | Konum | Önce | Sonra | Tam korunan | Kazanım | Kayıp | Kimlik değişti | Yeniden bulunan |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k,name in (("all","Tümü"),("DEV","DEV"),("P225","Web"),("original","İlk 484"),("five","P546 ekleri"),
                   ("three","Üç sıfat-fiil"),("near","Benzer kontroller"),("absent","Eksik yollar")):
        group=result["panel"][k]
        cols=("n","before","after","exact","gain","loss","id_change","cold_exact")
        lines.append("| "+name+" | "+" | ".join(str(group[t])for t in cols)+" |")
    lines+=["","İlk kol P548 kararlarını devralıyor. Son sütunda -DIK kararları P185’ten başlıyor, diğer iki desen korunuyor. "
        "Tam korumada iki panelde de kanonik anahtar ve fiziksel kimlikler aynı olmalı. Eksik kaynak yolları seçiciye yüklenmedi."]
    for r in result["cold_changes"]:
        note="yeniden bulundu" if r["current"] else "yeniden bulunamadı"
        lines+=["",f"- {r['raw']} · P548’e göre {note}. {r['reason']} · {text(r['context'])}"]
    lines+=["","Bu bir geliştirme denetimidir. Yeni eğitim, puanlama, A2 kalibrasyonu veya etiket düzeltmesi yok. "
        "Bağımsız değerlendirme ve BPE başarımı ölçülmedi.","",
        "[27 hedef](hedef_27.tsv) · [Ayrıntılı notlar](ETIKETLER.md) · [Karşıt bağlamlar](karsit_25.tsv) · "
        "[146 kontrol](kontrol_146.tsv) · [515 panel](panel_515.tsv) · [Ölçümler](sonuclar.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
