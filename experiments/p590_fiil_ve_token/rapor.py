"""Kanonik çözümleme, dizi eşleşmesi ve kayıpsız koruma raporu."""
from .hazirla import ARMS, SYSTEMS, PROTECT

LABELS = dict(p589="P589 geniş",dar="Dar",genis="Geniş")
GUARDS = dict(correct="Doğru kabul",gains="P589 kazanımı",prior41="P587 kazanımı",
              recovered="P588 düzeltmesi",blocks="Yanlış engelleme",history="Tarihsel eşleşme",
              comparison="Tepesini ve alanınızda",remaining="Diğer 49 konum",gaps="A1 eksiği",
              shared="Önceki ortak dizi",multiple="Önceki çoklu yol",repeats="İkileme")


def fmt(n):
    return f"{n:,}".replace(",",".")


def pair(item,arm):
    def word(value):
        return "evet" if value else "hayır"
    return word(item[arm+"_morph"])+" / "+word(item[arm+"_token"])


def report(summary,results,audit,cases):
    lookup = {(z["scope"],z["arm"]):z for z in results}
    lines = ["# P590 · Fiillerde çözümleme ve token dizisi","",
             "P589 geniş kolunda 22.224 doğru, 185 yanlış kabul ve 4.634 BPE dönüşü vardı. "
             "13 fiil konumunun 11'i DEV, ikisi P225 kaydı.","",
             "## Seçilen çözümlemeler ve diziler","",
             "| Kol | Morfoloji | Token dizisi | İkisi de | Yalnız morfoloji | Yalnız dizi | Hiçbiri |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        z = lookup["focus",arm]
        lines.append(f"| {LABELS[arm]} | {z['morph_ok']}/{z['morph_total']} | "
                     f"{z['token_ok']}/{z['token_total']} | {z['both']} | {z['morph_only']} | "
                     f"{z['token_only']} | {z['neither']} |")
    lines.extend(["","Morfoloji kanonik anahtarın tamamını, dizi ölçümü sıralı token kimliklerinin tamamını karşılaştırır. "
                  "Dizinin tek başına eşleşmesi morfoloji kazanımı sayılmaz.","",
                  f"132 adayın {audit['candidate_morph_ok']} tanesi kaynak çözümlemesiyle, "
                  f"{audit['candidate_token_ok']} tanesi kaynak dizisiyle eşleşiyor. "
                  f"Bunların {audit['candidate_token_only']} tanesi yalnız diziyi paylaşıyor. "
                  "Bu sayımlar aday havuzuna aittir. Seçim başarısı yukarıdaki 13 konumda ölçüldü.","",
                  "## Konum bazında morfoloji / token dizisi","",
                  "| Sözcük | Grup | P589 ile kaynak arasındaki fark | Kaynak dizisini paylaşan rakip | Dar | Geniş | Geniş karar |",
                  "|---|---|---|---|---|---|---|"])
    names = dict(supported="Destekli",deferred="Erteleme",comparison="Ayrı kontrol")
    for r in cases:
        lines.append(f"| {r['raw']} | {names[r['group']]} | {r['contrast']} | "
                     f"{'var' if r['shared_rival'] else 'yok'} | {pair(r,'dar')} | {pair(r,'genis')} | "
                     f"{r['genis_mode']} |")
    lines.extend(["","### P589'da bağlam desteği alan iki konum",""])
    for r in cases:
        if r["group"]=="supported":
            lines.append(f"- **{r['raw']}** · Dar kolda {r['dar_mode']}, geniş kolda {r['genis_mode']}. "
                         f"Geniş kolun gerekçesi “{r['genis_reason']}”.")
    lines.extend(["","İki ayrı kontrol 13 fiile veya 132 adaya eklenmedi. Yedi ortak dizi konumu 13 fiilin içindedir. "
                  "Dar kol güçlü yerel desteği, geniş kol ayrıca zayıf desteği ve BPE komşusu ipuçlarını kullanır. "
                  "Ortak dizi tek başına seçimi değiştirmez.","","## Tüm 28.450 konumda P589 ile karşılaştırma","",
                  "| Kol | Kazanım | Kayıp | Doğru kabul | Yanlış kabul | BPE | Hedef dışı | Hizasız değişim | Koruma ve kapsam |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"])
    for arm in ARMS:
        s = summary[arm]
        t = s["totals"]
        lines.append(f"| {LABELS[arm]} | {s['gains']} | {s['losses']} | {fmt(t['correct'])} | "
                     f"{t['wrong']} | {fmt(t['bpe'])} | {s['outside']} | {s['unaligned']} | "
                     f"{'Korundu' if s['preservation'] else 'İncele'} |")
    lines.extend(["","| Panel | Kol | Morfoloji | Token dizisi | Farklı anahtar, aynı dizi |",
                  "|---|---|---:|---:|---:|"])
    for name in ("DEV","P225","all_positions"):
        for arm in SYSTEMS:
            z = lookup[name,arm]
            lines.append(f"| {'Toplam' if name=='all_positions' else name} | {LABELS[arm]} | "
                         f"{fmt(z['morph_ok'])}/{fmt(z['morph_total'])} | "
                         f"{fmt(z['token_ok'])}/{fmt(z['token_total'])} | {z['token_only']} |")
    lines.extend(["","Bu son tabloda referansı belirli ve hizalı morfolojik kabuller ölçüldü. DEV için "
                  "kaynak anahtarının P578 havuzundaki tekil dizisi kullanıldı. Bağımsız DEV token etiketi yok. "
                  "Eksik ya da çoklu DEV yolları dizi paydasının dışında. P225 için kayıtlı full_ids kullanıldı. "
                  "Geleneksel doğru kabul sayısında P225'in tam eşleşme koşulu korunuyor.","",
                  "## Durumu, seçimi ve kimlikleri korunanlar","",
                  "| Grup | Başlangıç | Dar | Geniş |","|---|---:|---:|---:|"])
    for k,name in GUARDS.items():
        lines.append(f"| {name} | {fmt(PROTECT[k])} | {fmt(summary['dar']['kept'][k])} | "
                     f"{fmt(summary['genis']['kept'][k])} |")
    lines.extend(["","Listeler kesişir. Tarihsel 489 eşleşme 484 doğru ve beş BPE dönüşü içerir. "
                  "İki karşıt konum diğer 49 konumun içindedir. 98 A1 eksiği yanlış kabul toplamında kaldı.",
                  "","DEV ve P225 geliştirme verisidir. Eğitim, kalibrasyon, kapalı TEST ve yayın değişikliği yok."])
    return "\n".join(lines)+"\n"
