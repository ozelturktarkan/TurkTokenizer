"""Publish the R4BPE codec result separately from the unmet semantic target."""
import collections, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
import bootstrap
from common import save_json,sha
from report_s05six import read,table


def pct(x): return f'%{x:.4f}'.replace('.',',')


def main():
    dest = ROOT/'results_s06e_r4bpe'; result = read(dest/'routing-summary.json')
    assert result['status'] == 'COMPLETE' and read(dest/'contracts.json')['status'] == 'PASS'
    frozen = read(dest/'historical-freeze.json')
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    assert all(sha(ROOT/n) == h for n,h in result['source_hashes'].items())
    bundle = read(ROOT/'models/s06e-r4bpe/bundle.json'); vocab = read(ROOT/'models/s06e-r4bpe/vocab.json')
    # Reconcile the saved routing rows, independently of percentage calculation.
    for policy in ['selective','available']:
        rows = read(dest/(policy+'-routing-rows.json'))
        c = collections.Counter(); errors = []
        for r in rows:
            c['words'] += 1; c[r['route']] += 1
            if r['route'] == 'MORPH':
                c['morph_correct'] += r['correct_lemma_pos']
                c['morph_strict'] += r['correct_original']
                if not r['correct_lemma_pos']: errors.append(r)
        total = result['counts'][policy]['TOTAL']
        assert c['words'] == total['gold_words'] == 10023
        assert c['MORPH'] == total['morph_words'] and c['BPE'] == total['bpe_words']
        assert c['UNALIGNED_REFERENCE'] == total['unaligned_words'] == 512
        assert c['morph_correct'] == total['morph_correct_lemma_pos'] and c['morph_strict'] == total['morph_correct_original']
        save_json(dest/(policy+'-accepted-errors.json'),errors)
    total = result['counts']['selective']['TOTAL']; rates = result['rates']['selective']['TOTAL']
    report = '# S06E-R4BPE v0.1.0\n\n'
    report += '**Çalışan hibrit katman tamamlandı: R3 morfolojik analiz + bağımsız byte-BPE fallback + çakışmayan ID alanları. %92 doğru analiz ve en fazla %8 fallback hedefi henüz sağlanmadı.**\n\n'
    report += '## Güncel başarımın doğru okunması\n\n'
    report += table(['Ölçüm','Doğru / toplam','Oran','Anlamı'],[
        ['R3 ana lemma+tür seçimi','2655 / 3000',pct(2655/3000*100),'Bağlamlı R3 sisteminin ana doğruluğu'],
        ['Dört havuzun mevcut lemma+tür toplamı','7614 / 10023',pct(7614/10023*100),'Mevcut havuz eşleştiricilerine göre ağırlıklı toplam'],
        ['Karma geliştirme endeksi','7352 / 10023',pct(7352/10023*100),'Özellik uyumunu da içerir; tek biçimli doğruluk değildir'],
        ['Ana doğru aday kapsamı','2888 / 3000',pct(2888/3000*100),'Doğru adayın bulunması; seçildiği anlamına gelmez'],
        ['Ana yapısal ilk aday','2265 / 3000',pct(2265/3000*100),'Bağlamlı seçiciden önce ilk adayın lemma+türü']])+'\n\n'
    report += 'R3 yalnız kurallardan oluşmaz: morfolojik kural motoru, öğrenilmiş UA puanı, hizalı n-gram ve AB04 birlikte seçim yapar. %88,50’yi salt kural motorunun bağımsız doğruluğu diye adlandırmak doğru olmaz. MAIN/Reserve doğrudan lemma+tür, CALIB/CHECK kanonik tür dönüşümü kullanır; CALIB/CHECK’in eski sıkı ölçütü beyan edilmiş özellikleri de sınar. Bu nedenle 7614/10023 en yakın mevcut genel lemma+tür özetidir, dört havuzda baştan aynı etiket şemasıyla üretilmiş tek bir benchmark değildir.\n\n'
    report += '## Katmanlar\n\n'
    report += '```mermaid\nflowchart TD\n    A[Ham metin / baytlar] --> B{Kod, URL veya uzun parça?}\n    B -->|Evet| F[Bağımsız byte-BPE]\n    B -->|Hayır| C[R3 morfoloji ve bağlam]\n    C --> D{Karar ayrışmış, yüzey kayıpsız, ID sözlüğünde var mı?}\n    D -->|Evet| M[Kök ve ek ID dizisi]\n    D -->|Hayır| F\n    M --> I[Ortak ID akışı]\n    F --> I\n    I --> R[Kayıpsız geri çözüm]\n```\n\n'
    report += 'Morfolojik yolda her kök gerçekleşmesi sözlükteki lexeme kimliğini ve kök türünü, her ek gerçekleşmesi kayıt ID’sini ve biçimbirim ID’sini taşır. Sıfır eklerin kimliği korunur; yüzey karşılıkları boş bayttır. Çocuğ-/çocuk- veya büyük/küçük harf varyantları aynı sözlüksel kimliğe bağlanabilir; kayıpsız geri çözüm için farklı sayısal yüzey tokenları kullanılır. Sonraki dil modelinin bu ortak kök bilgisini kullanması ayrıca tasarlanmalıdır; yalnız ID sözlüğü bağlamı öğrenmiş bir dil modeli değildir.\n\n'
    report += 'BPE, normalize edilmeyen 256 baytlık tam alfabeden başlar. 3278 özgün TRAIN cümlesinin ham metninden 2048 birleştirme öğrenildi; toplam 2304 BPE tokenı vardır. Değerlendirme metni/etiketiyle BPE veya morfoloji sözlüğü eğitilmedi. Morfolojik ID sözlüğü sabit sözlük kök varyantlarından ve TRAIN’deki 79.499 adayın gerçekleşmelerinden derlendi. R3 parametreleri, dilbilgisi, sözcük/ek sözlükleri ve seçicileri değiştirilmedi; yeni syntax/relation/hard-negative eğitimi yapılmadı.\n\n'
    report += 'Sözcük olarak tanınmayan fakat bayt olarak temsil edilebilen girdiler `<unk>` üretmez. Geçerli Unicode metinler UTF-8 baytlarına kayıpsız çevrilir; UTF-8 olmayan ikili veri için `encode_bytes` / `decode_bytes` vardır. BPE’nin temsil edebilmesi o sözcüğün anlamını, kökünü veya eklerini doğru çözdüğü anlamına gelmez. Bilinen başka bir sözcüğe benzeyen yazım hatası da otomatik olarak saptanmış sayılmaz.\n\n'
    report += 'Kod çitleri, eşli satır içi ters tırnaklar, URL’ler ve 128 karakteri aşan boşluksuz parçalar canlı API’de morfolojiye girmeden yönlendirilir. Korunan bölgeler bağlam sınırıdır. Boşluklar ve noktalama da BPE ile saklandığından bayt ve ID oranları sözcük oranlarından farklıdır. Kod ağırlıklı bir girdide %8 fallback sınırı zorlanmaz.\n\n'
    report += '## ID alanları ve paket sözleşmesi\n\n'
    report += table(['Alan','İlk ID','Son ID (dahil)','Adet'],[[name,start,end-1,end-start] for name,(start,end) in vocab['ranges_half_open'].items()])+'\n\n'
    report += f"Toplam {len(vocab['entries']):,} ID alanı vardır. Sözlük yoğun aralıklarla tutulur; runtime sırasında ID üretilmez, hash ile token ID tahmin edilmez. Paket dosyaları ve bağımlılıklar SHA-256 ile denetlenir; çakışan aralık, yinelenen morfoloji anahtarı, yanlış eşleme ve bozuk bayt alfabesi reddedilir. Sözlük sürümü içinde ID’ler sabittir. Yeniden eğitim/sözlük değişimi yeni bir sürüm gerektirir; mevcut bir dil modelinin embedding tablosuyla kendiliğinden uyumlu değildir.\n\n"
    report += '220.532 kök yüzey varyantı kayıpsızlık ve izlenebilirlik sağlar fakat sözlük/embedding maliyeti yüksektir. Bu ilk sürüm minimal kelime dağarcığı iddiasında bulunmaz. Kök kimliği ile yüzey varyantını daha kompakt kodlama, ileride ayrı bir sürüm ve aynı roundtrip kontrolleriyle ele alınmalıdır.\n\n'
    report += '## Ölçülen yönlendirme ve hata\n\n'
    report += 'Birincil `selective` politikası hem lemma+tür hem işlevsel ek yolu model kararının ayrışmasını ister. Bu ayrışma kalibre olasılık değildir. Karşılaştırma kolu `available`, aday/yüzey/ID mevcutsa tercih edilen yolu kullanır. İki politika sonuçlar görülmeden kaydedildi; değerlendirme etiketine göre eşik seçilmedi.\n\n'
    report += table(['Politika','Morfoloji sözcüğü','BPE sözcüğü','Morfoloji oranı','Fallback oranı','Kabul edilen lemma+tür doğruluğu'],[
        [p,result['counts'][p]['TOTAL']['morph_words'],result['counts'][p]['TOTAL']['bpe_words'],
         pct(result['rates'][p]['TOTAL']['morph_route_percent_aligned']),pct(result['rates'][p]['TOTAL']['fallback_percent_aligned']),
         pct(result['rates'][p]['TOTAL']['accepted_lemma_pos_precision_percent'])] for p in ['selective','available']])+'\n\n'
    report += '**Yönlendirme yüzdelerinin paydası 9511 hizalı referans sözcüğüdür.** Diğer 512 referans sözcüğü eski token/etiket sınırlarıyla birebir eşleşmez; bunlar fallback diye yeniden etiketlenmedi. Temel genel başarım paydasında 10.023 sözcüğün tamamı kalır. Metinlerin bütün baytları, hizalanamayan referanslar dahil, yine kayıpsız kodlandı.\n\n'
    report += f"Birincil politikada kabul edilen {total['morph_words']} sözcüğün {total['morph_correct_lemma_pos']}'i doğru lemma+tür, **{total['morph_wrong_lemma_pos']}'u yanlış**. Eski özellik eşleştirmesi de kullanılırsa doğru {total['morph_correct_original']}, yanlış {total['morph_wrong_original']}; oran {pct(rates['accepted_original_match_precision_percent'])}. Fallback’e alınan {total['bpe_words']} sözcüğün {total['fallback_would_have_been_correct']}'sında R3’ün tercihi zaten doğruydu. Router yanlışların tamamını ayıramıyor.\n\n"
    report += '**%8’in altına düşmek tek başına başarı değil:** `available` fallback’i %4,4685’e indiriyor, ancak kabul edilen lemma+tür doğruluğu %81,2789’a düşüyor. Bu yüzden %95,5315 morfoloji kullanımı, %95,5315 doğru analiz diye sunulmadı.\n\n'
    report += table(['Havuz','Altın / hizalı sözcük','Morfoloji oranı','Fallback oranı','Kabul edilen lemma+tür doğruluğu'],[
        [pool,f"{result['counts']['selective'][pool]['gold_words']} / {r['aligned_denominator']}",pct(r['morph_route_percent_aligned']),
         pct(r['fallback_percent_aligned']),pct(r['accepted_lemma_pos_precision_percent'])]
        for pool,r in result['rates']['selective'].items() if pool != 'TOTAL'])+'\n\n'
    report += table(['Birincil fallback nedeni','Sözcük'],[[k.split(':',1)[1],v] for k,v in total.items() if k.startswith('reason:')])+'\n\n'
    report += f"736 değerlendirme girdisi / {total['input_bytes']} UTF-8 baytı her iki politikada da birebir geri kuruldu. Birincil hibrit çıktı {total['output_ids']} ID, aynı girdinin yalnız BPE karşılığı {total['pure_BPE_ids']} ID üretti. Hibritte BPE giriş baytı oranı {pct(rates['BPE_input_byte_percent'])}, çıktı ID oranı {pct(rates['BPE_output_ID_percent'])}; bunlar %14,9721 sözcük fallback oranıyla karıştırılmamalıdır. Bu sayılar performans/kalite garantisi değildir, ölçülen geliştirme girdilerinin token bütçesidir.\n\n"
    report += '## %92 için kalan iş ve kabul koşulları\n\n'
    report += '1. **Hedef etiketi sabitle:** kök lemma, türemiş lemma, sözcük türü, ek yolu ve yüzey sınırını ayrı gold alanlarıyla tanımla. MAIN/CALIB/CHECK/Reserve farklarını koruyarak yeni, bağımsız ve belge bazında ayrılmış bir değerlendirme kümesi oluştur. Mevcut havuzlar daha önce görülmüştür.\n'
    report += '2. **Morfolojiyi iyileştir:** MAIN’deki 112 aday/etiket uyuşmazlığını ve 233 mevcut adaylar arasındaki seçim hatasını ayrı çöz. Eksik doğru aday için sözlük/gramer; yanlış tercih için temsil ve puan bileşenleri gerekir. Ana kümede %92’ye varmak 2760 doğru tercih, yani bugünkü 2655’in üzerine net 105 düzeltme ister.\n'
    report += '3. **Router güvenini ölç:** yeni ayrılmış bir kalibrasyon kümesinde yanlış kabul ve gereksiz fallback maliyetini ölç. Son test etiketlerinden eşik seçme. Tek aday veya büyük model marjını doğruluk sertifikası sayma.\n'
    report += '4. **Birlikte kabul et:** aynı açık benchmarkta temel doğru analiz ≥%92; morfolojiye kabul edilen kısmın doğruluğu ≥%92; hedef Türkçe metin dağılımında fallback ≤%8; byte roundtrip %100 ve ID çakışması 0. Kod/yabancı dil oranı yüksek girdiler için fallback oranına kota koyma.\n\n'
    report += 'Bu sürüm 4. adımın yalnız kayıpsız temsil ve ID koşullarını sağladı. Temel R3 lemma+tür başarımı değişmedi. Deneysel R4BPE kullanılabilir; %92/%8 hedefi tamamlanmış veya üretim doğruluğu kanıtlanmış değildir.\n\n'
    report += '## Kullanım ve doğrulama\n\n'
    report += '```python\nfrom s06e_r4bpe import Tokenizer\ntok = Tokenizer()\nmetin = "Evlerimizden çıktık. 👩🏽‍💻"\nids = tok.encode(metin)\nassert tok.decode(ids) == metin\nbinary = bytes(range(256))\nassert tok.decode_bytes(tok.encode_bytes(binary)) == binary\n````\n'.replace('````','```')+'\n'
    report += '```powershell\npython -X utf8 s06e_r4bpe.py "Senin çocuğun uyudu." --output r4bpe.json\npython -X utf8 s06e_r4bpe.py --file metin.txt --include-native --output r4bpe-ayrintili.json\n```\n\n'
    report += '256 temel bayt, 58 bağımsız yavaş BPE referans karşılaştırması, 500 rastgele Unicode roundtrip’i, 12 canlı R3 eşlik örneği, 5 morfoloji öncesi bypass örneği, karışık kod/metin ve 9 bozuk model/ID reddi geçti. MAIN/CALIB/CHECK sabit R3 çıktılarından tekrar çözümsüz yönlendirildi; Reserve tam analizleri kaydedilmediği için R3 ile yeniden çalıştırıldı. 2655/2094/1942/923 lemma+tür sayıları ve 7352 karma endeksi birebir doğrulandı. İki politikanın 10.023 satırı ayrı yeniden toplandı. 198 tarihi dosya değişmedi.\n\n'
    report += '[Protokol](S06E-R4BPE-protokol.json), [sonuç JSON](results_s06e_r4bpe/routing-summary.json), [kabul edilen yanlışlar](results_s06e_r4bpe/selective-accepted-errors.json), [canlı karışık örnek](examples/s06e-r4bpe-hibrit.json), [giriş kodu](s06e_r4bpe.py), [kontroller](results_s06e_r4bpe/contracts.json).\n\n'
    report += '## Kaynaklar\n\n'
    report += 'Alt sözcüklerle açık sözlük yaklaşımı için [Sennrich, Haddow ve Birch (2016)](https://aclanthology.org/P16-1162/) incelendi. Byte tabanlı temsil ve BPE model seçenekleri [Hugging Face ön bölümleyici](https://huggingface.co/docs/tokenizers/en/api/pre-tokenizers) ve [BPE model belgeleri](https://huggingface.co/docs/tokenizers/en/api/models) ile karşılaştırıldı. Buradaki uygulama saf Python, bağımsız bir byte-BPE’dir; Hugging Face kodu veya hazır modeli çalıştırılmaz. %92 sonucu bu kaynaklardan çıkarılmadı; bizim ölçümlerimiz ayrı raporlandı.\n'
    (ROOT/'S06E-R4BPE-degerlendirmesi.md').write_text(report,encoding='utf-8')
    release = {'id':'S06E-R4BPE-v0.1.0','status':'EXPERIMENTAL_CODEC_COMPLETE_SEMANTIC_TARGET_OPEN',
        'entry':'s06e_r4bpe.py','policy':'selective','targets':result['targets'],
        'model_bundle_sha256':sha(ROOT/'models/s06e-r4bpe/bundle.json'),
        'evaluation_sha256':sha(dest/'routing-summary.json'),'report_sha256':sha(ROOT/'S06E-R4BPE-degerlendirmesi.md'),
        'production_promoted':False,'R3_semantic_accuracy_changed':False}
    save_json(ROOT/'models/s06e-r4bpe/release.json',release)
    print(json.dumps(release,ensure_ascii=False),flush=True)


if __name__ == '__main__': main()
