"""Store a separate, explicitly agent-authored review; never rewrite P21 labels."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
# Position follows the original queue; IDs/raw strings are checked below.
REVIEWS = [
 ('3.13.5','marka','reference_suspect','high','Bir marka için: marka, ticari marka adıdır; mark kökü + yönelme burada uygun görünmüyor.','keep_selected'),
 ('3.7.6','bu','selector_error','high','Olay bu: bu kendi başına gönderimde bulunuyor; ardından belirlediği bir ad gelmiyor. PRON adayı uygun.','prefer_reference'),
 ('3.7.72','ilk','annotation_convention','medium','İlk önce bütünü zarf işlevinde; ilk sözcüğünü sözcüksel ADJ veya bağlamsal ADV saymak etiketleme sözleşmesine bağlı.','leave_unresolved'),
 ('3.34.20','Gölü','reference_suspect','high','Eğirdir Gölü eşliğinde yapısında Gölü ad tamlaması başıdır; üçüncü kişi iyelik okuması uygun, belirtme nesnesi değil.','keep_selected'),
 ('3.58.2','anlattığı','annotation_convention','medium','Anlattığı kitabında: sıfat-fiil kitabı niteler; PART_DIK son türünü ADJ/NOUN kodlama farkını tek başına anlam hatası saymıyorum.','leave_unresolved'),
 ('3.34.28','kiliseleri','selector_error','high','Yusufelindeki kiliseleri görmek: kiliseler görmek eyleminin belirtili nesnesi; çoğul + CASE_ACC uygun. Bu cümlede iyelik okumasını destekleyen tamlayan yok.','prefer_reference'),
 ('3.68.46','çok','context_ambiguous','medium','Çok golcü oyuncusu var: çok sayıda golcü oyuncu veya çok golcü bir oyuncu okumaları mümkün; DET/ADV farkını bağlam tek başına kapatmıyor.','preserve_alternatives'),
 ('0.1.10','Açık','annotation_convention','medium','Açık piyasa işlemleri terimindeki büyük harf, açık sözcüğünü zorunlu olarak özel ad yapmaz; terim/özel ad etiketleme sözleşmesi incelenmeli.','leave_unresolved'),
 ('3.58.46','yıldızları','reference_suspect','high','Sektörün ustaları ve yükselen yıldızları: açık tamlayan sektörün tekil; çoğul yıldız + üçüncü tekil iyelik seçimi bağlamla uyumlu.','keep_selected'),
 ('3.13.9','ZORUNLU','selector_error','high','AMERİKA ZORUNLU MARKA başlığında zorunlu, markayı niteleyen sıfattır; tüm harflerin büyük olması özel ad için yeterli değil.','prefer_reference'),
 ('3.121.13','seçilecek','annotation_convention','medium','Seçilecek olursa birleşik yapısında gelecek çekimi ile yardımcı fiilden önceki sıfat-fiil çözümlemesi arasında temsil tercihi var; doğrudan anlam hatası sayılmaz.','leave_unresolved'),
 ('3.68.80','çok','reference_suspect','high','Çok oynanması: çok, oynanma miktarını/derecesini belirtiyor; ADV seçimi uygun, ADJ referansı kuşkulu.','keep_selected'),
 ('3.86.3','ancak','selector_error','high','Saatte ancak 21.5 km: ancak sınırlayıcı yalnızca anlamında, karşıtlık bağlacı değil; ADV uygun.','prefer_reference'),
 ('3.86.5','değil','annotation_convention','medium','Yalnızca X değil aynı zamanda Y: eşlemeli bağlama işlevi var; değil sözcüğünün sözlüksel olumsuz yüklem veya CONJ olarak kodlanması sözleşme farkı.','leave_unresolved'),
 ('3.76.9','karşı','annotation_convention','medium','Karşı karşıya gelmek çok sözcüklü bir yapı; ilk karşı için ADP/ADJ ayrımını yalnız bu referansla kesinleştirmiyorum.','leave_unresolved'),
 ('3.96.7','ile','reference_suspect','high','4045 sayılı yasa ile getirilen: ile araç/dayanak ilişkisi kuruyor; iki eş görevli öğeyi bağlamıyor. ADP seçimi uygun.','keep_selected'),
 ('3.121.30','karşımızda','annotation_convention','medium','Karşı + iyelik + bulunma ile ADJ + ZERO_NOUN üzerinden aynı sonuca gidiş, kökün sözlük türü/örtük adlaştırma tercihi; anlam farkı gösterilmedi.','leave_unresolved'),
 ('3.170.19','performansını','reference_suspect','high','Mevcut networklerin performansını: açık tamlayan üçüncü kişi; ikinci tekil iyelik referansı bağlamla uyuşmuyor.','keep_selected'),
 ('3.139.280','birlikte','selector_error','medium','Evlenmeden birlikte yaşamanıza: birlikte, yaşamak eylemini niteliyor; açık bir ile tümleyeni yok. Bu bağlamda ADV daha uygun; eksiltili tümleyen yaklaşımı ayrıca incelenebilir.','prefer_reference'),
 ('3.99.16','kurulabileceğinin','reference_suspect','high','Laik devletin kurulabileceğinin kanıtı: yan tümcenin açık öznesi devletin; ikinci tekil kişi iyeliği bağlamla uyuşmuyor, üçüncü tekil seçim uygun.','keep_selected'),
]


def main():
    source = ROOT/'experiments/p147_selector/error-review/review-first-20.jsonl'
    rows = [json.loads(line) for line in source.read_text(encoding='utf8').splitlines()]
    from collections import Counter
    counts = Counter()
    with (BASE/'review.jsonl').open('x', encoding='utf8') as stream:
        for row, (identifier, raw, category, confidence, reason, recommendation) in zip(rows, REVIEWS, strict=True):
            assert (row['id'], row['raw']) == (identifier, raw)
            counts[category] += 1
            stream.write(json.dumps({**row, 'review_status': 'AGENT_DRAFT_NOT_INDEPENDENT_HUMAN_GOLD',
                'category': category, 'linguistic_confidence': confidence, 'reason': reason,
                'recommendation': recommendation, 'eligible_as_training_label': False,
                'original_reference_unchanged': True}, ensure_ascii=False)+'\n')
    (BASE/'review-summary.json').write_text(json.dumps(dict(counts), ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(dict(counts))


if __name__ == '__main__':
    main()
