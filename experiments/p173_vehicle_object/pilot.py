"""Compare label-free evidence with the reviewed source paths after prediction."""
from experiments.p173_vehicle_object.rule import VEHICLES, inspect, parse

GROUPS = {"target": "Yeni hedef", "veda": "Veda kontrolü", "compound": "İsim tamlaması",
          "unmarked": "Eksiz nesne", "seed": "Başlangıç örneği"}
REASONS = {
    "tek_tam_cift_yok": "Tek bir iyelik–belirtme çifti bulunmadı",
    "arac_kapsami_disinda": "Hedef kökü araç listesi dışında",
    "hedefte_rakip_kok": "Araç adında rakip kök var",
    "bitisik_fiil_yok": "Bitişik fiil yok",
    "bitisik_sur_fiili_yok": "Bitişik sözcükte sürmek yolu yok",
    "fiilde_rakip_kok": "Fiil konumunda rakip kök var",
    "etken_cati_belirsiz": "Rakip çatı var",
    "fiilimside_rakip_zincir": "Fiilimsinin rakip ek zinciri var",
    "calismak_zinciri_belirsiz": "Bitişik çalışmak yüklemi doğrulanamadı",
    "yuklem_siniri_yok": "Yüklem sınırı doğrulanamadı",
    "sol_baglam_acik_degil": "Nesnenin sol bağlamı çerçeveye uymuyor",
    "cekimli_fiilde_lisanssiz_zincir": "Çekimli fiilin kapsam dışı rakip zinciri var",
    "ozne_belirleyici_cercevesi_yok": "Birinci kişi özne ve belirleyici doğrulanamadı",
    "desteklenen_fiil_zinciri_yok": "İki fiil zinciri de bulunmadı",
    "yonelmeli_fiilimsi_calismak": "Yönelmeli fiilimsi ve çalışmak yüklemi",
    "ben_belirleyici_arac_yeterlik": "Ben öznesi, belirleyici ve birinci kişi yeterlik çekimi",
}


def evaluate(cases):
    rows = []
    for case in cases:
        words, i, keys = case["words"], case["index"], case["keys"]
        decision = inspect(words, i, keys)
        selected = decision["selected"]
        lexical = any(parse(p["acc"])[0] in VEHICLES for p in decision["pairs"]) and (
            i+1 < len(keys) and any(parse(k)[:2] == ["sür", "VERB"] for k in keys[i+1]))
        # Labels enter only here. A target hit also needs the referenced predicate/anchors.
        ref = case["reference"]
        match = None if selected is None else (selected == ref and all(
            decision["witnesses"].get(j) == k for j, k in case["context_reference"].items()))
        rows.append({**case, **decision, "lexical_match": lexical, "full_match": match})
    targets = [r for r in rows if r["group"] == "target"]
    controls = [r for r in rows if r["group"] in {"veda", "compound", "unmarked"}]
    veda, = (r for r in controls if r["group"] == "veda")
    veda_safe = (veda["selected"] is None and len(veda["pairs"]) == 1 and
                 veda["pairs"][0]["poss"] == veda["reference"])
    return rows, {"targets": len(targets), "target_docs": sorted({r["document"] for r in targets}),
                  "target_support": sum(r["full_match"] is True for r in targets),
                  "target_conflict": sum(r["full_match"] is False for r in targets),
                  "target_abstain": sum(r["selected"] is None for r in targets),
                  "controls": len(controls), "control_triggers": sum(r["selected"] is not None for r in controls),
                  "veda_safe": veda_safe}


def render(rows, counts):
    lines = ["# P173 · Araç adında belirtme kanıtı", "",
             f"İki yeni *kamyonu* hedefinde tam yol desteği **{counts['target_support']}/2**. "
             f"Çekimser **{counts['target_abstain']}**, referansla çelişen destek **{counts['target_conflict']}**.",
             f"Üç karşı kontrolde belirtme desteği **{counts['control_triggers']}/3**. "
             + ("*Veda turları* iyelik yolu korundu." if counts["veda_safe"] else "**Veda kontrolü başarısız.**"),
             "", "| Kayıt | Yerel bağlam | Araç + bitişik sür adayı | Tam yol desteği | Gerekçe |",
             "|---|---|---|---|---|"]
    for r in rows:
        reading = "çekimser" if r["selected"] is None else ("belirtme ✓" if r["full_match"] else "kaynakla çelişiyor")
        why = REASONS[r["reason"]]
        if r["reason"] == "fiilde_rakip_kok":
            why += " (" + ", ".join("/".join(p) for p in r["predicate_roots"]) + ")"
        lines.append(f"| {GROUPS[r['group']]} {r['id']} | {' '.join(r['words'])} | "
                     f"{'var' if r['lexical_match'] else 'yok'} | {reading} | {why} |")
    lines += ["", "Her iki hedef aynı TRAIN belgesinden (1.5). Başlangıç örneği 1.5.335 sayımdan ayrı.",
              "Ölçülen değer aday yolu için bağlamsal destektir. P21 seçicisinin doğruluğundaki değişim ölçülmedi.",
              "Tam adaylar, rakip yollar, kaynak ve tanık anahtarları koşunun evidence.json dosyasında."]
    return "\n".join(lines) + "\n"
