"""Kaynak uyumu, değişmeyen yollar ve işlev önerileri farklı paydalardadır."""
from .hazirla import ARMS, BASE, SYSTEMS, PROTECT
from .kural import ROLE, NOUN, HOLD, P2, P3
from experiments.p597_coklu_fiziksel_yol.rapor import number

LABEL = {"p597":"P597 geniş","dar":"Dar","genis":"Geniş"}


def person(p):
    return {P2:"2. tekil",P3:"3. tekil","":"—","üçüncü":"3. kişi"}.get(p,p)


def report(summary,results,audit,cases,controls):
    idx = {(z["scope"],z["arm"]):z for z in results}
    lines = ["# P599 · Hakkında, iyelik kişisi ve ilgeç işlevi","",
             "Başlangıç P597 geniş koludur. 14 doğal konumun 44 adayı ve 44 fiziksel yolu karşılaştırıldı. "
             "Altı DEV konumunda kaynak çözümleme ve dizi mevcut. Sekiz P225 konumunda yalnız değişim izlenir.","",
             "| Kol | DEV çözümleme | DEV dizisi | Etiketsiz değişim | Doğru kabul | Yanlış kabul | Doğru token dizisi |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k in SYSTEMS:
        s = summary.get(k,{})
        f,z = idx["focus",k],idx["all_positions",k]
        lines.append(f"| {LABEL[k]} | {f['morph_ok']}/6 | {f['token_ok']}/6 | {s.get('unknown_changes',0)}/8 | "
                     f"{number(z['morph_ok'])}/22.409 | {s.get('totals',BASE)['wrong']} | {number(z['token_ok'])}/21.781 |")
    loss = next(r for r in cases if r["group"]=="loss")
    lines.extend(["","## P598’de değişen karar","","> "+loss["context"],"",
                  f"P597 ve kaynak · {person(loss['base_person'])}, {loss['p597_ids']}. "
                  "P598’in seçtiği dizi kişi kuralı yeniden hesaplanarak doğrulandı.",""])
    for k in ARMS:
        s = summary[k]
        kept = "önlendi" if s["avoided_loss"] else "sürüyor"
        lines.append(f"- **{LABEL[k]}** · Tamlayan ipucu {person(loss[k+'_owner'])}. "
                     f"P598 dizisi {loss[k+'_p598_ids']}. İşlev önerisi {loss[k+'_role']} "
                     f"({loss[k+'_why']}). Son seçim {person(loss[k+'_person'])}, {loss[k+'_ids']}. P598 kaybı {kept}.")
    lines.extend(["","İşlev önerisi ayrı bir bağlam açıklamasıdır. İkinci kişi ipucu korunabilirken "
                  "fiziksel seçim üçüncü kişide kalabilir. Bu, işlev veya kişi için bağımsız dilbilgisi doğrulaması sağlamaz.","",
                  "## İşlev önerileri","","| Kol | Grup | İlgeç işlevi | İyelikli ad | Belirsiz |","|---|---|---:|---:|---:|"])
    for k in ARMS:
        for code,name in (("known","DEV"),("unknown","P225"),("focus","Toplam")):
            c = summary[k]["roles"][code]
            lines.append(f"| {LABEL[k]} | {name} | {c.get(ROLE,0)} | {c.get(NOUN,0)} | {c.get(HOLD,0)} |")
    lines.extend(["","| Konum | Yazım | Dar | Geniş | Geniş kolun gerekçesi |","|---|---|---|---|---|"])
    for r in cases:
        lines.append(f"| {r['address']} | {r['raw']} | {r['dar_role']} | {r['genis_role']} | {r['genis_why'].replace('|','/')} |")
    lines.extend(["","## P597'den korunan kararlar","","| Küme | Dar | Geniş |","|---|---:|---:|"])
    for key,title in (("correct","Doğru kabul"),("token","Doğru token dizisi"),("prior4","P597 kazanımları"),
                      ("avoided","P596 sekiz konum"),("gains","P594 iki kazanım"),("previous52","P598 inceleme konumları"),
                      ("blocks","Engelleme"),("history","Tarihsel eşleşme"),("gaps","A1 eksiği")):
        cells = [f"{number(summary[k]['kept'][key])}/{number(PROTECT[key])}" for k in ARMS]
        lines.append("| "+" | ".join([title,*cells])+" |")
    lines.extend(["","Koruma listeleri örtüşür. Açık kayıtların korunması, önceki seçimin aynı kaldığını gösterir.",""])
    for k in ARMS:
        s = summary[k]
        result = "Korumalar sağlandı" if s["preservation"] else "Koruma denetimi geçilemedi"
        lines.append(f"- **{LABEL[k]}** · {result}. Hedefte {s['retained']}/14 seçim aynı. Hedef dışında "
                     f"{s['outside']} değişim, {s['losses']} doğru kabul kaybı ve {s['token_losses']} doğru dizi kaybı.")
    lines.extend(["","## Yapay karşıtlar","",
                  "Bu örneklerde beklenen davranış elle tanımlandı. Örnekler doğal metin puanlarına eklenmedi.","",
                  "| Bağlam | Dar | Geniş | Dar kişi değişimi | Geniş kişi değişimi |","|---|---|---|---|---|"])
    for t in controls:
        lines.append(f"| {t['context']} | {t['dar_role']} | {t['genis_role']} | "
                     f"{'var' if t['dar_changed'] else 'yok'} | {'var' if t['genis_changed'] else 'yok'} |")
    lines.extend(["","DEV ve P225 geliştirme kayıtlarıdır. Bu deneyde A1, modeller, sözlük, BPE, etiketler ve yayın sabit kaldı. "
                  "Eğitim, kalibrasyon ve kapalı TEST kullanımı yoktur."])
    return "\n".join(lines)+"\n"
