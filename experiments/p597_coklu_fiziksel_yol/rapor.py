"""Tekil referans doğruluğunu, alternatif dizilere üyelikten ayrı göster."""
from .hazirla import ARMS, SYSTEMS, GROUPS, PROTECT, BASE

LABEL = {"p596":"P596 geniş","dar":"Dar","genis":"Geniş"}


def number(n):
    return f"{n:,}".replace(",",".")


def report(summary,results,audit,cases):
    index = {(z["scope"],z["arm"]):z for z in results}
    lines = ["# P597 · Birden fazla token yolu olan dokuz DEV konumu","",
             "P596 geniş başlangıç alındı. 2.497 cümle ve 28.450 konumda iki gölge kol karşılaştırıldı. "
             "Dokuz hedefte 39 adayın 49 yolu var. Konum bazında 48 farklı dizi ve 19 referans yolu doğrulandı.","",
             "| Kol | Hedefte çözümleme | Olası dizilerle uyum | Doğru kabul | Yanlış kabul | Doğru token dizisi | Kazanım | Kayıp |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        s = summary.get(arm,{})
        t = index["focus",arm]
        z = index["all_positions",arm]
        wrong = s.get("totals",BASE)["wrong"]
        lines.append(f"| {LABEL[arm]} | {t['morph_ok']}/9 | {t['set_ok']}/9 | "
                     f"{number(z['morph_ok'])}/22.409 | {wrong} | {number(z['token_ok'])}/21.781 | "
                     f"{s.get('gains',0)} | {s.get('losses',0)} |")
    lines.extend(["","Dokuz hedefte tekil token referansı yok. Bir dizinin olası referans yollarından biriyle "
                  "eşleşmesi yalnız küme uyumu olarak sayıldı. 21.781 dizilik payda değişmedi. "
                  "P21’in aynı anahtar için seçtiği temsilci dizi, doğru etiket olarak kullanılmadı.",""])
    for arm in ARMS:
        s = summary[arm]
        result = "Korumalar sağlandı." if s["preservation"] else "Korumalar veya kapsam denetimi geçilemedi. P596 tabanı korunsun."
        lines.append(f"- **{LABEL[arm]}** · {result} Hedef dışı {s['outside']} değişim, {s['other_wrong']} farklı yanlış, "
                     f"{s['unaligned']} hizasız değişim ve {s['token_losses']} doğru dizi kaybı.")
    lines.extend(["","## Dokuz karar","","Her hücre sırasıyla kaynak çözümlemesi ve olası token dizileriyle uyumu gösterir. "
                  "Artı eşleşmeyi, eksi uyuşmazlığı gösterir.","",
                  "| Sözcük | Konum | Aday / yol | Dar | Geniş | Kanıt veya erteleme gerekçesi |",
                  "|---|---|---:|---|---|---|"])
    for r in cases:
        def marks(arm):
            return " / ".join("+" if r[arm+f] else "−" for f in ("_morph","_in_set"))
        lines.append(f"| {r['raw']} | {r['address']} | {r['candidate_count']} / {r['path_count']} | "
                     f"{marks('dar')} | {marks('genis')} | {r['lock'] or r['reason']} |")
    lines.extend(["","Özel ad etiketi ile bağlamda beklenen tür ayrışabilir. Büyük harf veya aday sayısı tek başına "
                  "özel ad kanıtı sayılmadı. Öbek başındaki belirleyici ve zamir yorumları da bağlama göre yarışabilir. "
                  "Şüpheli etiketler puanda kaldı.","","## Kapsam ve karşılaştırma","","Hücrelerde çözümleme ve tekil dizi uyumu var. "
                  "Ölçülemeyen dizi için çizgi kullanıldı.","","| Küme | P596 geniş | Dar | Geniş |","|---|---:|---:|---:|"])
    for key,title in [*((g,g) for g in GROUPS),("other_same_form","Aynı yazımdaki diğer konumlar"),
                      ("avoided","Önlenen sekiz kayıp"),("pending","Altı açık konum"),
                      ("DEV","DEV"),("P225","P225"),("all_positions","Toplam")]:
        cells = [title]
        for k in SYSTEMS:
            z = index[key,k]
            seq = f"{number(z['token_ok'])}/{number(z['token_total'])}" if z["token_total"] else "—"
            cells.append(f"{number(z['morph_ok'])}/{number(z['morph_total'])} · {seq}")
        lines.append("| "+" | ".join(cells)+" |")
    lines.extend(["","## P596 ile değişmeden kalan kararlar","","| Küme | Dar | Geniş |","|---|---:|---:|"])
    for key,title in (("correct","Doğru kabul"),("token","Doğru token dizisi"),("avoided","P596 sekiz konum"),
                      ("gains","P594 kazanımları"),("same_form_correct","Aynı yazımdaki doğrular"),
                      ("pending","Altı açık konum"),("same","Önceki aynı yazımlar"),("blocks","Engelleme"),
                      ("history","Tarihsel eşleşme"),("gaps","A1 eksiği"),("suspect","Kaynak şüphesi")):
        values = [f"{number(summary[k]['kept'][key])}/{number(PROTECT[key])}" for k in ARMS]
        lines.append("| "+" | ".join([title,*values])+" |")
    lines.extend(["","Kümeler örtüşür. Açık konumların korunması önceki kararın değişmediğini gösterir. "
                  "P596'nın iki kilitsiz yeniden seçimi ve dört yapay örneği bu koşuda yeniden puanlanmadı. "
                  "DEV ve P225 geliştirme verileridir. Eğitim, kalibrasyon, kapalı TEST ve yayın işlemi yoktur."])
    return "\n".join(lines)+"\n"
