"""Kabul, kaynak eşleşmesi ve dizi paydalarını ayrı göster."""


def num(n):
    return format(n,",").replace(",",".")


def rate(x,y):
    if not y:
        return "—"
    percent = format(100*x/y,".2f").replace(".",",")
    return f"{num(x)}/{num(y)} (%{percent})"


def report(result):
    s = result["sizes"]
    counts = result["counts"]
    m = {(x["scope"],x["arm"]):x for x in result["metrics"]}
    a,b = (m["all_positions",k] for k in ("p571","genis"))
    verdict = "Kapanış denetimi geçti." if result["passed"] else "Kapanışta fark bulundu."
    lines = ["# P600 · Genel kapanış denetimi","",f"**{verdict}**",
             f"P571’in {s['original_wrong']} yanlış kabulünden {s['gains']} konum P597 genişte kaynakla eşleşti. "
             f"P597 genişte {s['remaining']} yanlış kabul var. "
             f"P571’in doğru kabullerinde {s['losses']} kayıp görüldü.",""]
    if result["errors"]:
        lines += ["## İncelenecek farklar","",*["- "+x for x in result["errors"]],""]
    lines += ["## Kayıtlı kararların karşılaştırması","",
              "| Veri | Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Doğru / değerlendirilen kabul |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for scope,title in (("DEV","DEV"),("P225","P225"),("all_positions","Toplam")):
        for arm,name in (("p571","P571"),("genis","P597 geniş")):
            r = m[scope,arm]
            lines.append(f"| {title} | {name} | {num(r['correct'])} | {r['wrong']} | {num(r['unknown'])} | "
                         f"{num(r['bpe'])} | {r['split']} | {rate(r['correct'],r['evaluated'])} |")
    lines += ["",f"DEV’de {m['DEV','genis']['correct']-m['DEV','p571']['correct']:+d}, "
              f"P225’te {m['P225','genis']['correct']-m['P225','p571']['correct']:+d} net doğru kabul. "
              f"Yanlış kabulde göreli azalma {rate(a['wrong']-b['wrong'],a['wrong'])}.",
              "", "## Kapsam ve token dizisi","",
              "| Ölçüm | P571 | P597 geniş |","|---|---:|---:|"]
    for title,x,y in (("Kabul / tüm konumlar","accepted","total"),
                      ("Doğru kabul / tüm konumlar","correct","total"),
                      ("Doğru kabul / etiketi belirli konumlar","correct","known"),
                      ("Morfolojik anahtar eşleşmesi / değerlendirilen kabul","morph_ok","morph_total"),
                      ("Tekil token dizisi eşleşmesi / karşılaştırılabilen dizi","token_ok","token_total"),
                      ("Çoklu referans yollarından birine uyum","in_set_ok","in_set_total"),
                      ("BPE / tüm konumlar","bpe","total")):
        lines.append(f"| {title} | {rate(a[x],a[y])} | {rate(b[x],b[y])} |")
    lines += ["", f"P597 genişteki {num(b['bpe'])} BPE dönüşünün {num(b['rejected'])} tanesinde "
              f"reddedilen öneri kaynakla eşleşiyor. {num(b['bpe_unlabeled'])} dönüşte tam referans yok. "
              "BPE’ye dönüş kendi başına hata sayılmadı. Doğru kabulün tüm konumlara oranı etiketsiz ve "
              "bölünmüş konumları da paydada tutar.",
              "", "DEV’de kabulün doğruluğu kaynak anahtarıyla ölçülür. P225’te hem anahtar hem arşivdeki "
              "tam ID dizisi eşleşmelidir. DEV için tekil dizi P578’deki tek kodlanabilir kaynak yolundan gelir. "
              "Çoklu yol uyumu ayrı sayılır. Kabul ölçümü tüm tokenizer veya BPE başarımı anlamına gelmez.",
              "",f"{result['gains_with_same_ids']} kazanımda ID dizisi aynı kaldı, "
              f"{result['gains_with_new_ids']} kazanımda değişti. Tüm panelde {s['token_gains']} yeni doğru "
              f"dizi ve {s['token_losses']} doğru dizi kaybı var. {s['token_unscored']} değerlendirilen kabulde "
              "tekil dizi puanı yok.", "", "## 388 konumun dağılımı","",
              "| Grup | Konum | DEV | P225 | Doğru dizi / tekil referans |",
              "|---|---:|---:|---:|---:|"]
    for key,title in (("gains","Kazanım"),("gaps","A1’de kaynak adayı yok"),
                      ("suspect","Olası kaynak uyuşmazlığı"),("pending","Açık çözümleme"),
                      ("multiple","Çoklu referans yolu")):
        r = m[key,"genis"]
        dev = result["by_panel"][key]["DEV"]
        web = result["by_panel"][key]["P225"]
        lines.append(f"| {title} | {r['total']} | {dev} | {web} | {rate(r['token_ok'],r['token_total'])} |")
    lines += ["",f"Kalan {s['remaining']} uyuşmazlığın {s['present']} tanesinde kaynak adayı var. "
              "A1 eksiği ayrı izlenir. Kaynak şüphesi önceki incelemenin yorumudur. "
              "Bu örnekler yanlış kabul sayısında tutuldu ve etiketler değiştirilmedi.",
              "", "## Adres ve koruma denetimi","",
              "| Küme | Beklenen | Gözlenen | Aynı adres | Eksik | Fazla |","|---|---:|---:|---:|---:|---:|"]
    titles = dict(gains="Kazanımlar",gaps="A1 eksikleri",suspect="Kaynak şüphesi",pending="Açık",
                  multiple="Çoklu yol",original_wrong="P571 yanlışları",remaining="Kalan yanlışlar",
                  present="Kaynak adayı olanlar",original="P571 doğruları",correct="P597 doğruları",
                  token="P597 doğru dizileri",blocks="Engellemeler",history="Tarihsel kararlar",
                  prior4="P597 kazanımları")
    for row in result["controls"]:
        cells = [num(row[k]) for k in ("expected","observed","common","missing","extra")]
        lines.append("| "+titles[row["group"]]+" | "+" | ".join(cells)+" |")
    h = result["history_states"]
    lines += ["",f"Tarihsel kontrollerde {h.get('correct',0)} doğru kabul ve {h.get('bpe',0)} BPE var. "
              f"Koruma kümeleri örtüşür. P571 yanlışları dışında {s['outside']} değişiklik, "
              f"iki hizasız kabulde {result['unaligned_changes']} değişiklik bulundu.",
              "", "## Tekrar üretim ve sınırlar","",
              f"{num(counts['sentences'])} cümle, {num(counts['slots'])} sözcük birimi, "
              f"{num(counts['accepted'])} kabul ve {num(counts['candidates'])} aday denetlendi. "
              f"{counts['changed_choices']} cümlede morfolojik seçim, {counts['changed_sentences']} cümlede "
              "aralık bazında çıktı dizisi değişti. Her iki çıktının da özgün metne geri çözümü doğrulandı.",
              "", "P571 arşivindeki çıktılarla P597 genişin kayıtlı seçimleri karşılaştırıldı. P599 açıklamaları "
              "kararlara eklenmedi. DEV ve P225 geliştirme verileridir. Bu ölçüm bağımsız genelleme, canlı "
              "P597 motoru veya yayına hazır olma kanıtı sağlamaz. Eğitim, kalibrasyon, kapalı TEST erişimi, "
              "model değişikliği ve yayın yapılmadı.",
              "", "## Başlıca dosyalar",""]
    for filename in ("p571_yanlis_388.tsv","kazanim_238.tsv","kalan_150.tsv","aday_var_52.tsv","a1_eksik_98.tsv",
                     "olcumler.tsv","korumalar.tsv","adres_farklari.tsv","kayiplar.tsv","dizi_kayiplari.tsv",
                     "eski_yanlis_disinda.tsv","dogru_oneri_bpe.tsv","sonuclar.json","receipt.json","run.log"):
        lines.append(f"- [{filename}]({filename})")
    return "\n".join(lines)+"\n"
