"""Kaynak puanını, bağlamsal incelemeyi ve seçimin korunmasını ayrı yaz."""
from experiments.p597_coklu_fiziksel_yol.rapor import number
from .hazirla import ARMS, SYSTEMS, GROUPS, LABELS, PROTECT, BASE

LABEL = {"p597":"P597 geniş","dar":"Dar","genis":"Geniş"}


def report(summary,results,audit,cases):
    index = {(z["scope"],z["arm"]):z for z in results}
    lines = ["# P598 · Kaynak etiketi ve bağlam kanıtı","","P597 geniş tabanında 50 cümledeki 52 konum "
             "incelendi. 283 adayın 293 fiziksel yolu, konum bazında 231 farklı dizi ve 57 olası referans yolu doğrulandı.",
             "","## Kaynakla eşleşen son kararlar","",
             "| Kol | Hedefte çözümleme | Tekil dizi | Çoklu yol uyumu | Doğru kabul | Yanlış kabul | Doğru token dizisi | Kazanım | Kayıp |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        s = summary.get(arm,{})
        t,z = index["focus",arm],index["all_positions",arm]
        wrong = s.get("totals",BASE)["wrong"]
        lines.append(f"| {LABEL[arm]} | {t['morph_ok']}/52 | {t['token_ok']}/47 | {t['set_ok']}/5 | "
                     f"{number(z['morph_ok'])}/22.409 | {wrong} | {number(z['token_ok'])}/21.781 | "
                     f"{s.get('gains',0)} | {s.get('losses',0)} |")
    lines.extend(["","Dokuz eski çoklu konumdan P597’de düzelmiş dördü kontrolde kaldı. "
                  "Beş açık konumda olası referans yollarıyla uyum ayrı sayıldı. Tekil dizi paydası sabit kaldı.",""])
    for arm in ARMS:
        s = summary[arm]
        outcome = "Korumalar sağlandı." if s["preservation"] else "Koruma veya kapsam denetimi geçilemedi. P597 geniş tabanı korunsun."
        lines.append(f"- **{LABEL[arm]}** · {outcome} Hedef dışında {s['outside']} değişiklik, {s['other_wrong']} farklı yanlış, "
                     f"{s['unaligned']} hizasız değişiklik ve {s['token_losses']} doğru dizi kaybı.")
    lines.extend(["","## Bağlam işaretlerinin desteklediği okumalar","",
                  "Tek başına en yüksek desteği alan aday P597 seçimi, kaynak veya üçüncü bir okuma olarak gruplandı. "
                  "Birden fazla aday en yüksek desteği paylaşırsa eşitlik, olumlu işaret bulunmazsa yetersiz kanıt kaydedildi. "
                  "Bu tablo önceki etiketleri değiştirmez. Öneriler yukarıdaki kazanımlara eklenmez.","",
                  "| Kol | Grup | P597 seçimi | Kaynak | Üçüncü aday | Eşit | Yetersiz |",
                  "|---|---|---:|---:|---:|---:|---:|"])
    for arm in ARMS:
        for group in (*GROUPS,"focus"):
            c = summary[arm]["support"][group]
            cells = [str(c.get(k,0)) for k in ("mevcut","kaynak","üçüncü","eşit","yetersiz")]
            lines.append("| "+" | ".join([LABEL[arm],LABELS.get(group,"Toplam"),*cells])+" |")
    lines.extend(["","## Gruplar ve panel","",
                  "Hücrelerde kaynak çözümlemesi ve tekil token dizisi uyumu var. Tekil referans yoksa çizgi kullanıldı.","",
                  "| Küme | P597 geniş | Dar | Geniş |","|---|---:|---:|---:|"])
    for key,title in [*LABELS.items(),("prior4","P597 kazanımları"),("other_same_form","Diğer aynı yazımlar"),
                      ("gaps","A1 eksiği"),("DEV","DEV"),("P225","P225"),("all_positions","Toplam")]:
        cells = [title]
        for k in SYSTEMS:
            z = index[key,k]
            seq = f"{number(z['token_ok'])}/{number(z['token_total'])}" if z["token_total"] else "—"
            cells.append(f"{number(z['morph_ok'])}/{number(z['morph_total'])} · {seq}")
        lines.append("| "+" | ".join(cells)+" |")
    lines.extend(["","## Değişmeden kalan kararlar","","| Küme | Dar | Geniş |","|---|---:|---:|"])
    for key,title in (("correct","Doğru kabul"),("token","Doğru token dizisi"),("prior4","P597 kazanımları"),
                      ("peers","Aynı yazımdaki doğrular"),("avoided","P596 sekiz konum"),("gains","P594 iki kazanım"),
                      ("blocks","Engelleme"),("history","Tarihsel eşleşme"),("gaps","A1 eksiği")):
        values = [f"{number(summary[k]['kept'][key])}/{number(PROTECT[key])}" for k in ARMS]
        lines.append("| "+" | ".join([title,*values])+" |")
    lines.extend(["","Koruma listeleri örtüşebilir. A1 eksiği olan 98 konum yanlış kabul sayısında yer alır. "
                  "Bu konumlarda kaynak anahtarı havuzda yoktur.","","## Konum bazında bağlam incelemesi","",
                  "Dar ve geniş sütunları bağlam desteğini gösterir. Son iki sütun geniş koldaki işaretleri ve nihai işlemi açıklar. "
                  "Aday ve kaynak gerekçelerinin tümü baglam_52.tsv dosyasında yer alır.",""])
    for group in GROUPS:
        lines.extend(["### "+LABELS[group],"","| Konum | Sözcük | Dar | Geniş | Öne çıkan işaret | Son işlem |",
                      "|---|---|---|---|---|---|"])
        for r in cases:
            if r["group"]==group:
                why = " / ".join(r["genis_top_proof"]) or "—"
                lines.append(f"| {r['address']} | {r['raw']} | {r['dar_support']} | {r['genis_support']} | "
                             f"{why} | {r['genis_mode']} |")
        lines.append("")
    lines.append("DEV ve P225 geliştirme verileridir. Kaynak şüphesi ve dilbilgisel işaretler inceleme önerisidir. "
                 "Eğitim, kalibrasyon, kapalı TEST ve yayın işlemi yoktur.")
    return "\n".join(lines)+"\n"
