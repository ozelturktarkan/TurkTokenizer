"""Publish the ready-to-train receipt only after the independent material audit."""
from datetime import datetime,timezone
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit import data,model
from experiments.p177_document_train.prepare import BASE,MAT,MANIFEST,PRIOR
from experiments.p177_document_train.valency import READERS
from stable_p21 import ROOT,digest


def tr(n):
    return f"{n:,}".replace(",",".")


def seal():
    m=data.read(MANIFEST)
    v=data.read(MAT/"verification.json")
    if (not m["ready"] or v["material"]!=m["material_sha256"] or
            m["train_count"]!=v["results"]["train"]["rows"] or v["results"]["train"]["rows"]<=500000):
        raise ValueError("Önce güncel materyalin doğrulanması gerekiyor")
    if (BASE/"LATEST_RUN.txt").exists():
        raise ValueError("Açılmış eğitim koşusu için hazırlık yeniden mühürlenemez")
    train=v["results"]["train"]
    hold=v["results"]["document_holdout"]
    prior=data.read(MAT/"ranker-train-prior.json")["labels"]
    info=ROOT/"DEVAM-NOKTASI-P177.md"
    info.write_text(f"""# P177 · Belge ayrımlı iyelik ve belirtme eğitimi

**Yerel eğitime hazır.** [BASLAT-P177.cmd](BASLAT-P177.cmd) ile önce P176 mimarisindeki A3 eğitilir, ardından yeni A3’e bağlı A2 fit ve eşik belgelerinde kalibre edilir. Eğitim kullanıcının çalıştıracağı aşamadır.

| Teslim edilen materyal | A3 TRAIN | Ayrı belgelerde tanı |
|---|---:|---:|
| Benzersiz hedef | {tr(train['rows'])} | {tr(hold['rows'])} |
| Belge grubu | {tr(train['documents'])} | {tr(hold['documents'])} |
| İyelik | {tr(train['labels'][model.POSS])} | {tr(hold['labels'][model.POSS])} |
| Belirtme | {tr(train['labels'][model.ACC])} | {tr(hold['labels'][model.ACC])} |
| Farklı kök | {tr(train['roots'])} | {tr(hold['roots'])} |

TRAIN’de {tr(m['train']['evidence']['counted_yemek_kaşığı'])} sayılı *yemek kaşığı* örneği vardır. Eğitimdeki sözcük pencereleri tekildir. Tanı belgeleriyle ortak belge, cümle imzası ve sözcük penceresi sayısı sıfırdır. Belge birimi kaynağa göre oturum, makale veya normalize tarif başlığıdır. Dış materyalin biçimbilim ve sözdizimi otomatik etiketlere veya sınırlı bağlam kalıplarına dayanır.

P21 ve A1 kilidi doğrulanır. A3, P176’nın özellikleri ve aynı tam adaylar üzerinde sıfırdan eğitilir. Sınıf ağırlıkları önceden belirlenmiştir. Özgün TRAIN’deki {tr(prior[model.POSS])} iyelik ve {tr(prior[model.ACC])} belirtme örneğinin oranları kullanılır. A2 ayrı fit belgelerindeki yeni A3 önerilerinden öğrenir, eşik ayrı belgelerde P21 yanlış ve belirsiz kabul bütçesine göre seçilir. Yeniden kullanılan DEV ve dış kaynak tanısı farklı tablolarda gösterilir.

[Veri kartı](experiments/p177_document_train/VERI-KARTI.md) · [Örnek dosyası](experiments/p177_document_train/material/train.jsonl.gz) · [Temizlik ve sayım](experiments/p177_document_train/material/manifest.json) · [Belge denetimi](experiments/p177_document_train/material/verification.json)

Koşuda günlük yolu `experiments/p177_document_train/LATEST_RUN.txt` içinde yer alır. Tamamlandığında aynı pilot klasöründe `SONUC.md` P21, P176 ve P177’yi karşılaştırır. Kaydedilmiş A3’ten sonra kesinti olursa aynı başlatıcı model makbuzunu doğrulayıp A2 aşamasından devam eder.
""",encoding="utf8")
    files=[*BASE.glob("*.py"),BASE/"BASLAT.cmd",ROOT/"BASLAT-P177.cmd",BASE/"VERI-KARTI.md",info,
           model.BASE/"preparation-receipt.json",PRIOR/"result.json",PRIOR/"receipt.json",PRIOR/"dev-id-decisions.json",
           *READERS,MANIFEST,MAT/"ranker-train-prior.json",MAT/"verification.json",MAT/"stratified-sample.json"]
    atomic_json(BASE/"preparation-receipt.json",dict(sha256={p.relative_to(ROOT).as_posix():digest(p) for p in files},
                material_sha256=m["material_sha256"],a1=m["A1"],training_started=False))
    atomic_json(BASE/"status.json",dict(state="READY",phase="awaiting_local_A3_training",training_started=False,
                train=train["rows"],document_holdout=hold["rows"],updated_utc=datetime.now(timezone.utc).isoformat()))


if __name__=="__main__":
    seal()
