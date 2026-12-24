from experiments.p242_dative_aorist.report import number


def render(result, rows):
    lines = ["# P244 · Sözcükler arasındaki boşluksuz virgül", "",
             f"P243'te BPE'ye düşen altı doğrulanmış tam yolun **{result['opened']}/6** tanesi "
             "özgün cümlede kaynakla eşleşen fiziksel ID'lerle yayımlandı.", "",
             "| Hedef | P243 ID | P244 rota ve ID | A2 puanı | Tam yol açıldı |",
             "|---|---|---|---:|---|"]
    for r in rows:
        if r["group"] == "confirmed":
            b = r["p244"]
            lines.append(f"| {r['raw']} | {r['p243']['emitted']} | {b['route']} {b['emitted']} | "
                         f"{number(b['score'])} | {'evet' if r['opened'] else 'hayır'} |")
    ch, = (r for r in rows if r["group"] == "chandrika")
    control, = (r for r in rows if r["group"] == "second_gate_rejection")
    lines += ["", "## Chandrika Kumaratunga", "", "> " + ch["text"], "",
              "| Sözcük | P243 rota ve ID | P244 rota ve ID | P244 A2 | Doğru yol açıldı |",
              "|---|---|---|---:|---|"]
    for word, a, b, ok in (("göreve", ch["dative_before"], ch["dative_after"], ch["dative_ok"]),
                            ("gelir", ch["p243"], ch["p244"], ch["verb_ok"])):
        lines.append(f"| {word} | {a['route']} {a['emitted']} | {b['route']} {b['emitted']} | "
                     f"{number(b['score'])} | {'evet' if ok else 'hayır'} |")
    b = control["p244"]
    lines += ["", "## TÜKETİM", "",
              f"Sınır izni **{'açık' if b['boundary']['allowed'] else 'kapalı'}**. A2 puanı {number(b['score'])}, "
              f"eşik {number(b['threshold'])}. P244 çıktısı **{b['route']} {b['emitted']}**. "
              f"Eşik altı ret aynı BPE ID’lerini korudu mu? **{'Evet' if result['tuketim_bpe'] else 'Hayır'}.**",
              "", "## Diğer sekiz TRAIN konumu", "",
              "| Hedef | Kaynak denetimi | P243 → P244 | P244 ID |", "|---|---|---|---|"]
    labels = {"broader_pos_match":"Kaynakta daha dar sözcük türü", "source_alignment_problem":"Referans hizalaması sorunlu",
              "reference_path_differs":"Önceki aday kaynak yoluyla uyuşmuyor",
              "no_proposal":"Önceki A3 önerisi boş",
              "multiple_commas_and_reference_differs":"Çoklu virgül ve referans uyuşmazlığı"}
    for r in rows:
        if r["group"] in labels:
            lines.append(f"| {r['raw']} | {labels[r['group']]} | {r['p243']['route']} → {r['p244']['route']} "
                         f"| {r['p244']['emitted']} |")
    lines += ["", "Panelde izlenen sözcüklerin dışındaki rota veya ID değişimleri", ""]
    if result["changes_outside_marked_words"]:
        lines.extend(f"- {transition} · {count} konum" for transition, count in result["changes_outside_marked_words"].items())
    else:
        lines.append("Diğer tüm sözcükler aynı rota ve ID’leri verdi.")
    lines += ["", f"İki kol da {result['roundtrips']}/{result['sentences']} cümleyi özgün yazımıyla geri çözdü. "
              f"{result['checked_commas']} virgülün aralığı ve ID’leri denetlendi. "
              "Cümlenin diğer sözcüklerindeki değişimler ve virgül konumları koşunun `decisions.json` dosyasında.",
              "", "Bu panel daha önce incelenmiş TRAIN kayıtlarından oluşuyor. P185 sabit tabandır.", ""]
    return "\n".join(lines)
