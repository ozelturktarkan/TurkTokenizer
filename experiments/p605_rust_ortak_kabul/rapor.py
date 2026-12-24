"""Konum, kimlik, rakip ve puan farklarını ayrı göster."""
from .karsilastir import STAGES


def n(value):
    return format(value, ",").replace(",", ".")


def verdict(result):
    if not result["final_match"]:
        return "P571’in son kararlarında veya token dizilerinde fark var."
    if not result["structural_match"]:
        return "Son kararlar eşleşti. Ara aşamalarda veya koruma denetimlerinde fark var."
    if not result["same_as_p604"]:
        return "P571 kararları eşleşti. P604 kollarında değişim var."
    if result["exact"]:
        return "P571 kararları, ara adımlar, puanlar ve sıralı kimlikler eşleşti."
    if result["scores_close"]:
        return "Tüm kararlar ve kimlikler eşleşti. A2 puanlarında küçük sayısal fark var."
    return "Kararlar ve kimlikler eşleşti. A2 sayısal farkı inceleme gerektiriyor."


def report(result):
    t = result["totals"]
    lines = ["# P605 · P571 ortak kabul motorunun Rust karşılaştırması", "", "**" + verdict(result) + "**", "",
             f"Konum kararları {n(t['same_positions'])}/{n(t['positions'])}. "
             f"Aynı sıralı ID dizisini veren cümleler {n(t['same_sequences'])}/{n(t['sentences'])}. "
             f"Rust {n(t['tokens'])}, P571 {n(t['reference_tokens'])} kimlik üretti. "
             f"Cümle içinde farklı ID sayısı {n(t['id_diffs'])}.",
             "", "## Koruma grupları", "",
             "| Grup | Aynı kalan | Hedef |", "|---|---:|---:|"]
    for k, title in [("correct", "Doğru kabul"), ("blocks", "Engellenen yanlış"),
                     ("history", "Tarihsel eşleşme"), ("historical_accepted", "↳ Doğru kabul"),
                     ("historical_bpe", "↳ Doğru aday mevcut, BPE korundu"), ("panel", "Panelin tamamı"),
                     ("gains", "P185’e göre kazanım"), ("restored", "Geri alınan doğru")]:
        lines.append(f"| {title} | {n(result['guards'][k])} | {n(result['expected'][k])} |")
    lines += ["", "Gruplar kesişir. Tarihsel bölümde hem adayın fiziksel kimlikleri hem de son çıktı denetlenir.",
              "", "## Tam yol ölçümü", "", "Her hücre Rust / P571 sırasındadır.", "",
              "| Veri | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş |",
              "|---|---:|---:|---:|---:|---:|"]
    for panel, c in [*result["by_panel"].items(), ("Toplam", t)]:
        row = [f"{n(c[k])} / {n(c['ref_'+k])}" for k in ("correct", "wrong", "unknown", "bpe", "split")]
        lines.append(f"| {panel} | " + " | ".join(row) + " |")
    lines += ["", f"P571’e göre {n(t['lost'])} doğru kaybı, {n(t['gained'])} yeni doğru var.",
              "", "## Ara karar ve fiziksel yol denetimi", "",
              f"- {n(t['spans'])} birimde {n(t['span_diffs'])} yapısal fark görüldü.",
              f"- {n(t['slots'])} sözcük biriminin {n(t['stage_diffs'])} tanesinde aşama veya gerekçe farkı var.",
              f"- P567 rakip önerileri Rust / arşiv {n(t['alternatives'])} / {n(t['reference_alts'])}. "
              f"Ayrıntılı P567 kaydında {n(t['alternative_diffs'])} fark var.",
              "- P571’de kayıtlı kol özetiyle aynı cümleler " +
              ", ".join(f"{a} {n(t['arm_'+a])}" for a in ("P185", "A", "B")) + ".",
              "", "| Aşama | İlk fark | Tüm farklar |", "|---|---:|---:|"]
    for stage in STAGES:
        lines.append(f"| {stage} | {n(t.get('first_'+stage, 0))} | {n(result['stage_differences'][stage])} |")
    scores = result["scores"]
    lines += ["", "## A2 sayısal denetimi", "",
              f"Üç Rust kolunun kayıtlı P604 çıktılarıyla farklı cümle ve kol çifti sayısı {n(t['changed_vs_604'])}. "
              f"Son çıktıda Python P571 ile {n(scores['different'])} puan farkı var. "
              f"Tek yanda eksik {scores['missing']}, en büyük mutlak fark {scores['max_abs']:.9g}, "
              f"1e−12 üzerinde {scores['above_1e_12']}. Bu sınır yalnız raporlama içindir.",
              "", "DEV ve P225 geliştirme verileridir. Eğitim, kalibrasyon ve yayın yapılmadı. P601 aktarımı ve bağımsız Rust kurulum denetimi bekliyor.",
              "", f"Ayrıntılar `runs/{result['run']}/sonuclar.json` ve `farklar.tsv.gz` dosyalarında.", ""]
    return "\n".join(lines)
