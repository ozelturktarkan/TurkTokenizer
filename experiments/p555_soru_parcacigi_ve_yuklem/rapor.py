"""Kullanıcı koşusunun yüklem bağlantısı, kişi ve tür sonuçları."""
import json
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import table

def label(key):
    return {"NOUN":"ad","ADJ":"sıfat-fiil"}.get(json.loads(key)[-1],"diğer")

def answer(x):
    return "evet" if x else "hayır"

def number(w):
    return {"AGR_1_SING":"1. tekil","AGR_2_SING":"2. tekil","AGR_3_SING":"3. tekil",
            "AGR_1_PLUR":"1. çoğul","AGR_2_PLUR":"2. çoğul","AGR_3_PLUR":"3. çoğul"}.get(w["person"],"—")

def detail(out,rows):
    lines=["# P555 · Soru parçacığı ve çekimli yol",""]
    for w in rows:
        lines += [f"## {w['raw']} · {w['address']}","",w["context"],"",
            f"- Önceki sözcük “{w['prior_raw']}” ({w['prior_address'] or '—'}), "
            f"parçacık “{w['particle_raw']}” ({w['particle_address'] or '—'}, {number(w)}).",
            f"- Yerel eylem “{w['local'] or '—'}”. Beklenen dış yüklem {w['expected'] or 'yok'}, "
            f"bulunan {w['actual'] or 'yok'}. {w['why']}.",
            f"- Sıfat-fiilden başlanınca {label(w['adj_result'])}, addan başlanınca {label(w['noun_result'])}. "
            f"Kaynak {label(w['target_reference'])}.",""]
        for name,k in (("Önceki sözcüğün kaynağı","prior_reference"),("Parçacığın kaynağı","particle_reference"),
                       ("Yükleme bağlanan çekim","verb_keys"),("Parçacık","particle_keys"),
                       ("İlgeç","adp_keys"),("Emir","imperative_keys")):
            value=json.loads(w[k])
            if k.endswith("_keys"):
                value=[json.loads(v) for v in value]
            lines.append(f"- {name} · `{json.dumps(value,ensure_ascii=False)}`")
        lines.append("")
    lines+=["## Önceki 21 bağ","","| Öbek | Konum | Yerel eylem | Dış yüklem | Önceki yüklem |",
            "|---|---|---|---|---|"]
    for v in table(out/"takdirde_21.tsv"):
        lines.append(f"| {v['phrase']} | {v['address']} | {v['local_raw'] or '—'} | "
                     f"{v['outer_raw'] or '—'} | {v['prior_raw'] or '—'} |")
    atomic(out/"BAGLANTILAR.md","\n".join(lines)+"\n")


def report(result,out):
    rows=table(out/"soru_2.tsv")
    detail(out,rows)
    f=result["focus"]
    x=f["decisions"]
    a,t,c,p=f["all"],f["types"],result["controls"]["all"],result["panel"]
    lines=["# P555 · Soru parçacığı ve yüklem","",
        f"“Değiştirebilir miyim?” için iki konum ve iki tam yol eşleşti mi? **{answer(x['link_hit'])}**. "
        f"“İsteyeceği için mi?” için dış yüklem ertelendi mi? **{answer(x['ellipsis_held'])}**.",
        f"Önceki kazanımlar {x['restored_kept']}/17, kontrol {c['exact']}/142, "
        f"iki başlangıçta ortak panel koruması {p['both_exact']}/489.","",
        "## İki soru","",
        "| Bağlam | Parçacıkta kişi | Yerel eylem | Dış yüklem | Beklenti karşılandı mı? |",
        "|---|---|---|---|---|"]
    for w in rows:
        lines.append(f"| {w['prior_raw']} {w['particle_raw']}? | {number(w)} | {w['local'] or '—'} | "
            f"{w['actual'] or '—'} | {answer(w['passed']=='True')} |")
    lines+=["",f"Parçacık konumu, kişi ve kaynak yolu {x['particle_paths']}/2. "
            f"İlgeç ve emir yolları birlikte görüldü mü? {answer(x['adp_and_imperative'])}.",
            "","İlk örnekte çekimin ve parçacığın kaynak konumları ve tam yolları aranır. "
            "İkinci örnekte hem rakip yollar görülmeli hem yerel eylem korunmalı hem de dış yüklem ertelenmeli.",""]
    for w in rows:
        lines.append(f"- **{w['raw']}** · {w['why']}.")
    lines+=["","## Tür ve bağlantı ayrı ölçüldü","",
        "| Sözcük | Kaynak | Sıfat-fiil girişinden | Ad girişinden |","|---|---|---|---|"]
    for w in rows:
        lines.append(f"| {w['raw']} | {label(w['target_reference'])} | {label(w['adj_result'])} | {label(w['noun_result'])} |")
    lines+=["","P555 yalnız yüklem bağlantısını sınar. Kaynakla eşleşen girişin korunması ve yanlış girişin düzelmesi ayrı sayılır. "
        "Bağ referansları ajan taslağıdır. Bu geliştirme kayıtları bağımsız değerlendirme için kullanılmadı.","",
        f"- P547’nin 18 tarihsel kaybından geri kazanılan {t['retry_recovered']}/18. İlk doğru seçimler {t['first_kept']}/18.",
        f"- P554’teki 21 öbekte yerel eylem {a['local_paths']}/21, açık dış yüklem {a['outer_paths']}/20. "
        "Eksiltili soru bu 21 kayda dâhil. Diğer soru doğal karşıt grubunda.",
        f"- Sıfat-fiil girişini koruyan karşıtlar {x['probes_kept']}/9. Biri doğal, dördü tasarım, dördü tek kanıt çıkarımı.",
        f"- “İstedikleri” korundu mu? {answer(x['protected_adj'])}. Sıfat-fiil alt kümesi {x['adj_kept']}/110.",
        f"- Kontrol eşleşmeleri {c['after']}/146. P554’e göre {c['loss']} kayıp, {c['gain']} kazanım.",
        f"- DEV {p['DEV']['after']}/412, P225 web {p['P225']['after']}/103. 515 panel konumunun "
        f"{p['scope_count']} tanesinde koşul dalı çalıştı. Önceki karardan {p['all']['exact']}/489, "
        f"baştan kurunca {p['all']['cold_exact']}/489 aynı çözümleme ve ID dizisi korundu.","",
        "Eğitim, kalibrasyon, kapalı TEST, etiket veya üretim değişikliği yok.","",
        "[İki soru](soru_2.tsv) · [Bağlantılar](BAGLANTILAR.md) · [17 koruma](koruma_17.tsv) · "
        "[21 bağ](takdirde_21.tsv) · [18 seçim](tur_18.tsv) · [Karşıtlar](karsit_9.tsv) · "
        "[Sıfat-fiiller](sifat_fiil_110.tsv) · [Kontrol](kontrol_146.tsv) · [Panel](panel_515.tsv) · "
        "[Sonuç](sonuclar.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
