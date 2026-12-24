"""Reconcile original metrics and paired regressions without changing gold."""
import collections
import json
import math
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from report_s05six import read, rows, headline, table

DEST = ROOT / 'results_s06e_r5'


def main():
    base = read(ROOT / 'results_s06e_r3/matched/summary.json')
    new = read(DEST / 'lexical/summary.json')
    assert new['status'] == 'COMPLETE'
    assert all(sha(ROOT / n) == h for n, h in new['source_hashes'].items())
    frozen = read(DEST / 'historical-freeze.json')
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    old_route = read(ROOT / 'results_s06e_r4bpe/routing-summary.json')
    route = read(DEST / 'lexical/routing-summary.json')
    bh, nh = headline(base), headline(new)
    original_rows = read(ROOT / 'results_s06e_r4bpe/selective-routing-rows.json')
    new_rows = read(DEST / 'lexical/selective-routing-rows.json')
    changes = []; change_counts = collections.defaultdict(collections.Counter)
    for i, (b, a) in enumerate(zip(original_rows, new_rows, strict=True)):
        assert (b['pool'], b['document'], b['surface']) == (a['pool'], a['document'], a['surface'])
        before = b.get('correct_lemma_pos', False); after = a.get('correct_lemma_pos', False)
        if before != after:
            change_counts[a['pool']]['fixed' if after else 'regressed'] += 1
            changes.append({'row_index': i, 'pool': a['pool'], 'document': a['document'],
                'surface': a['surface'], 'gold': [a['gold_lemma'], a['gold_pos']],
                'before': b['preferred'], 'after': a['preferred'], 'fixed': after,
                'route_before': b['route'], 'route_after': a['route']})
    total = sum(change_counts.values(), collections.Counter())
    assert total['fixed'] - total['regressed'] == nh['lemma_pos_index'] - bh['lemma_pos_index']
    assert route['counts']['selective']['TOTAL']['base_preferred_lemma_pos'] == nh['lemma_pos_index']
    assert route['counts']['selective']['TOTAL']['base_preferred_original'] == nh['development_index']
    main_rows = rows(DEST / 'lexical/context-token-scores.jsonl')
    aggregated = sum((collections.Counter(r['metrics']) for r in main_rows), collections.Counter())
    assert len(main_rows) == 3000
    assert all(new['context']['counts'][k] == v for k, v in aggregated.items())
    missing = [r for r in main_rows if not r['metrics']['candidate_lemma_pos']]
    selection = [r for r in main_rows if r['metrics']['candidate_lemma_pos'] and not r['metrics']['preferred_correct']]
    assert len(missing) + len(selection) == 3000 - nh['main_preferred']
    save_json(DEST / 'remaining-errors.json', {'missing_candidate': missing, 'selection_with_candidate': selection,
        'adjudication': 'UNADJUDICATED_ORIGINAL_GOLD_PRESERVED'})
    pool_table = []; risk_table = []; acceptance = {}
    for name, field, metric in [('MAIN', 'context', 'preferred_correct'), ('CALIB', 'calib', 'preferred_lemma_pos'),
                                ('CHECK', 'check', 'preferred_lemma_pos'), ('RESERVE', 'reserve', 'preferred_correct')]:
        b = base[field]['counts'] if field == 'context' else base[field]
        a = new[field]['counts'] if field == 'context' else new[field]
        n = a['words']; assert n == b['words']
        pool_table.append([name, n, f"{b[metric]}/{n} (%{100*b[metric]/n:.4f})",
            f"{a[metric]}/{n} (%{100*a[metric]/n:.4f})", change_counts[name]['fixed'], change_counts[name]['regressed']])
        risk_table.append([name, b['selected_correct'], a['selected_correct'], b['selected_wrong'], a['selected_wrong']])
        acceptance[name + '_no_preferred_loss'] = a[metric] >= b[metric]
        acceptance[name + '_no_wrong_commit_increase'] = a['selected_wrong'] <= b['selected_wrong']
        assert change_counts[name]['fixed'] - change_counts[name]['regressed'] == a[metric] - b[metric]
    acceptance['pooled_lemma_pos_gain'] = nh['lemma_pos_index'] > bh['lemma_pos_index']
    acceptance['contracts_pass'] = read(DEST / 'contracts.json')['status'] == 'PASS'
    accepted = all(acceptance.values())
    b = old_route['rates']['selective']['TOTAL']; a = route['rates']['selective']['TOTAL']
    routing_table = [[label, f"%{b[k]:.4f}", f"%{a[k]:.4f}"] for label, k in [
        ('Morfolojiye yönlendirilen / hizalı sözcük', 'morph_route_percent_aligned'),
        ('BPE / hizalı sözcük', 'fallback_percent_aligned'),
        ('Kabul edilen morfoloji: doğru lemma+tür', 'accepted_lemma_pos_precision_percent'),
        ('Doğru kabul edilen morfoloji / tüm altın sözcük', 'correct_morph_lemma_pos_percent_all_gold'),
        ('BPE / giriş baytları', 'BPE_input_byte_percent'),
        ('BPE / çıkış ID’leri', 'BPE_output_ID_percent')]]
    targets = {'base_analysis_92': 100*nh['lemma_pos_index']/10023 >= 92,
        'accepted_precision_92': a['accepted_lemma_pos_precision_percent'] >= 92,
        'fallback_at_most_8': a['fallback_percent_aligned'] <= 8}
    summary = {'status': 'COMPLETE', 'baseline': bh, 'lexical': nh,
        'paired_changes': {'TOTAL': dict(total), **{k: dict(v) for k, v in change_counts.items()}},
        'development_acceptance': acceptance, 'development_acceptance_passed': accepted,
        'default_promoted': False, 'targets': targets,
        'main_remaining': {'missing_candidate': len(missing), 'selection_with_candidate': len(selection)},
        'new_unseen_test': False, 'historical_files_unchanged': len(frozen)}
    save_json(DEST / 'paired-selection-changes.json', changes)
    save_json(DEST / 'comparison.json', summary)
    references = {}
    for pool in ['calib', 'check']:
        for ref in read(ROOT / f'upstream/training/{pool}256.json'):
            references[pool.upper(), ref['id']] = ref['text']
    for ref in read(ROOT / 'upstream/base/evaluation/imst-reserve128.json')['rows']:
        references['RESERVE', ref['id']] = ref['text']
    regressions = []
    for row in changes:
        if row['fixed']: continue
        text = (next(r['sentence'] for r in main_rows if r['document_id'] == row['document']
                     and r['surface'] == row['surface']) if row['pool'] == 'MAIN'
                else references[row['pool'], row['document']])
        regressions.append({**row, 'text': text, 'review_status': 'UNADJUDICATED',
            'review_topic': 'POSSIBLE_NOUN_PRON_CONVENTION' if row['gold'][1] == 'NOUN'
                and row['after'][1] == 'PRON' else 'SENTENCE_SELECTION_REGRESSION',
            'gold_changed': False, 'counted_as_regression': True})
    save_json(DEST / 'regression-review.json', regressions)
    save_json(ROOT / 'models/s06e-r5/release.json', {'id': 'S06E-R5BPE-Lexical-v0.1.0',
        'status': 'EXPERIMENTAL', 'development_acceptance_passed': accepted,
        'default_promoted': False, 'semantic_92_fallback_8_complete': all(targets.values()),
        'bundle_sha256': sha(ROOT / 'models/s06e-r5/bundle.json')})
    decision = ('Önceden belirtilen dar geliştirme kabul koşulları geçti. Yine de bağımsız test ve güven kalibrasyonu olmadığı için varsayılan sürüm değiştirilmedi.'
                if accepted else 'Önceden belirtilen geliştirme kabul koşulları geçmedi. Bu kol deney olarak saklandı; varsayılan sürüm değiştirilmedi.')
    failures = ', '.join(k for k, v in acceptance.items() if not v) or 'Yok'
    all_guard_failures = ', '.join(k for k, v in new['guards_vs_R3'].items() if not v) or 'Yok'
    diagnosis = read(DEST / 'score-diagnosis.json')
    assert diagnosis['cases'] == 20 and diagnosis['by_kind'] == {'RECOVERED_NOT_SELECTED': 19, 'REGRESSION': 1}
    assert diagnosis['script_sha256'] == sha(ROOT / 'tools/diagnose_s06e_r5.py')
    assert all(r['candidate_search_complete'] for r in diagnosis['rows'])
    text = f'''# S06E-R5: sözcük türü aday onarımı

Sabit R3 puanlayıcısıyla genel havuzda doğru lemma+tür **{bh['lemma_pos_index']}/10023 → {nh['lemma_pos_index']}/10023** oldu: **%{100*bh['lemma_pos_index']/10023:.4f} → %{100*nh['lemma_pos_index']/10023:.4f}**. {total['fixed']} hata düzeldi, {total['regressed']} yeni hata oluştu; net {nh['lemma_pos_index']-bh['lemma_pos_index']:+d}. Bunlar önceden görülen geliştirme havuzlarının sonuçlarıdır; bağımsız genelleme başarısı veya kusursuz anlam doğruluğu değildir.

{decision} Geçmeyen koşullar: {failures}.

## Yapılan değişiklik

“hangi/bütün” için DET, “bura/ora/şura” için PRON okumaları eklendi. Aynı yer bildiren zamir ailesindeki “nere” zaten PRON olarak kayıtlıydı. [UD Turkish-GB'nin elle etiketlenmiş dilbilgisi örnekleri](https://universaldependencies.org/treebanks/tr_gb/index.html) bu olası türleri destekliyor. Kaynak yalnızca ek okumalara dayanak oldu; mevcut ad/sıfat okumaları silinmedi ve tercih zorlanmadı. Örneğin “bir bütün” ad okumasını koruyor.

Morfolojik geçişler, adım sınırları, UA ve hizalı n-gram ağırlıkları, AB04, R3 kişi kısıtları ve karar eşikleri değişmedi. Yeni syntax/relation/hard-negative eğitimi yapılmadı. Puanlayıcı yeni aday sözlüğüyle yeniden eğitilmedi; bu deney sözlük katkısını ayrı ölçüyor. Eksik adaylar önceden gözlenen hatalardan hareketle incelendiği için bu çalışma kör test değildir.

## Özgün lemma+tür ölçümleri

{table(['Havuz','Sözcük','R3','R5','Düzelen','Yeni hata'], pool_table)}

MAIN ve RESERVE özgün doğrudan lemma+tür eşleştiricisini; CALIB/CHECK özgün kanonik POS eşleştiricisini kullanır. Toplam bu mevcut ölçütlerin birleşimidir. Etiketler veya eşleştiriciler değiştirilmedi. Özellikleri de içeren heterojen eski endeks {bh['development_index']} → {nh['development_index']}; bunu tek biçimli tam morfoloji doğruluğu diye yorumlamıyoruz.

MAIN aday kapsaması **{base['context']['counts']['candidate_lemma_pos']}/3000 → {new['context']['counts']['candidate_lemma_pos']}/3000**. Kalan {3000-nh['main_preferred']} yanlış tercihin {len(missing)} tanesinde altın lemma+tür adayı yok; {len(selection)} tanesinde aday var ama seçilemiyor. Bunlar özgün altına göre teşhis sınıflarıdır; tüm etiketlerin dilbilimsel olarak doğrulandığı anlamına gelmez.

Adayı bulunduğu halde seçilemeyenler 233 → {len(selection)} oldu. Bu artışın temel nedeni, eski eksik-aday grubundaki 19 hatanın artık adaylı-seçim grubuna taşınmasıdır. Yeni sözlük 24 örneğin aday açığını kapattı; bunların 5'i doğru seçildi.

## Kesin kararların riski

{table(['Havuz','R3 doğru kesin','R5 doğru kesin','R3 yanlış kesin','R5 yanlış kesin'], risk_table)}

Toplam yanlış kesin karar {bh['committed_wrong_total']} → {nh['committed_wrong_total']}. Karar ayrışması kalibre edilmiş doğruluk olasılığı değildir; yeni adayın bulunması otomatik olarak doğru veya güvenli seçim sağlamaz.

Daha geniş tarihsel R3 kontrol listesindeki gerilemeler: {all_guard_failures}. Dar geliştirme kabulü bu ikincil sonuçları geçersiz kılmaz.

Dört yeni hatanın üçü “oralardan”, “oraları”, “Şuramda” için özgün NOUN etiketinden PRON tercihine geçiştir. Bunlar ad/zamir etiket geleneği bakımından inceleme gerektiriyor; otomatik olarak doğru kabul edilmedi. Dördüncüsü “işaretler” sözcüğünde ad yerine eylem seçimidir. Tam bağlamları `results_s06e_r5/regression-review.json` içinde; dördü de yukarıdaki sayılarda hata olarak kaldı.

## Doğru adaylar neden hâlâ seçilemiyor?

Açığı kapatılan ama seçilemeyen **19 MAIN örneğinin tamamında** doğru lemma+tür adayı mevcut ve aday araması tamamlanmış durumda. Puan toplamlarını bağımsız hesaplayarak, doğru adayı zorunlu tutan en iyi alternatif ile seçilen çözümü karşılaştırdık. En büyük olumsuz puan katkısı 12 örnekte AB04 sözcük bileşeni, 1 örnekte AB04 yol bileşeni, 6 örnekte morfolojik n-gram bileşeni oldu. İnceleme, tutulan plan adayları içindedir; sınırsız bütün yapıların arandığı iddia edilmez.

“Fidan için burayı biraz kaz.” örneğinde doğru zamir adayına UA yerel puanı **+2,3304**, AB04 yol puanı **+2,0116** avantaj sağlıyor. Tür n-gramı **−2,4245**, morfoloji n-gramı **−3,2857** etkisiyle doğru tercih toplamda **−1,3682** geride kalıyor. “Dağ orada kalacak” örneğinde ise AB04 sözcük farkı **−7,2891**; bu, sözlüğe doğru adayı eklemenin tek başına yeterli olmadığını somutlaştırıyor.

MAIN'deki yeni “işaretler” gerilemesi de ayrı kaydedildi. Doğru çözüm farkı **−0,2424**; bu karşılaştırmada en büyük olumsuz bileşen temel kural puanı. Yeni bir belirleyici adayı cümlenin başka sözcüğündeki seçimi de değiştirebildiğinden, onarımlar bütün cümle ve karşıt örneklerle değerlendirilmelidir. Ayrıntılar `results_s06e_r5/score-diagnosis.json` dosyasında.

## Hibrit katmana etkisi

{table(['Ölçüm','R4BPE','R5BPE'], routing_table)}

Yönlendirme paydası **9511 hizalı sözcük**. Diğer **512** altın sözcük, hizalanamadığı için yönlendirme oranına katılmadı; genel 10023 sözcüklük doğruluk hesabında kaldı. Boşluk/noktalama ve kod baytları sözcük oranıyla karıştırılmadı. `available` tanı kolu ayrıca kaydedildi; ana politika `selective` olarak kaldı. %92'lik kota uygulanmadı.

Mevcut **224294 ID** aynı anlam ve baytlarla korundu; kaynağa dayanan **15 kök biçimi**, **[224294, 224309)** aralığına eklendi. BPE modeli, BPE ID'leri ve ek ID'leri değişmedi. Yeni çözücü eski ID'leri okur; eski R4 çözücüsü yeni 15 ID'yi tanımaz. Model tüketen uygulamalar yeni paket sürümünü açıkça kullanmalıdır.

## Doğrulama ve kalan iş

736 metnin iki yönlendirme politikasıyla geri çözümlemesi bire bir eşleşti. {new['candidate_audit']['preserved_candidates']} eski aday örneği 736 metinde korunarak karşılaştırıldı; {new['candidate_audit']['added_candidates']} yeni aday örneği üretildi. 32 sözcük ve 11 cümle sözleşmesi; bağımsız amaç puanı denetimi, aday sırası, önbellek, kod bölgesi geçişi, ID devamlılığı ve eski bayt alfabesi kontrolleri geçti. Kişi tanısı 16/19, bölümleme tanısı 10/14, işlevsel yol 8/14 olarak korundu. {len(frozen)} tarihsel dosyanın hash'i değişmedi.

%92 doğruluk ve en çok %8 fallback koşulları birlikte karşılanmadı. Genel havuzda %92 için en az {math.ceil(.92*10023)} doğru sözcük gerekir; mevcut sonuca göre {math.ceil(.92*10023)-nh['lemma_pos_index']} ek doğru karar eksik.

Sonraki hedef, bu dökümde görülen AB04/UA/n-gram temsil ve sayım uyuşmazlığını aynı TRAIN verisi üzerinde ayırarak incelemek; gözlenen 19 hataya toplu bonus vermemektir. Kök lemma ile türemiş sözlük lemması da ayrı alanlarda, kaynak ve belirsizlik bilgisiyle ele alınmalı. [BOUN'un PART istatistikleri](https://universaldependencies.org/treebanks/tr_boun/tr_boun-pos-PART.html), da/de'nin aynı kaynakta bile farklı türlerde etiketlendiğini gösteriyor: tümünü PART yapmak veya doğru saymak kabul edilebilir bir onarım değil. Özgün altın korunmalı; önerilen etiket düzeltmeleri ayrı, insan incelemesine açık bir çizelge olmalı. Bağımsız güven kalibrasyonu ancak bu ayrımdan sonra anlamlı olur.

## Kullanım

Morfoloji: `s06e_r5.Tokenizer().analyze_sentence(metin)`

Hibrit: `s06e_r5bpe.Tokenizer().encode(metin)` ve aynı nesnenin `decode(idler)` yöntemi.

Bu deney için girişler, kaynak hash'leri, tüm havuz sonuçları ve çiftli değişiklik listeleri `results_s06e_r5/` altında; ID eki `models/s06e-r5/` altında saklanır. R3 ve R4 giriş noktaları korunur.
'''
    (ROOT / 'S06E-R5-degerlendirmesi.md').write_text(text, encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
