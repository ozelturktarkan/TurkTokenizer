"""Finalize S06E v0.1.1 using the predeclared R2 acceptance criteria."""
import collections
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from report_s05six import read, rows, headline, table
from report_s05_ablation import paired, bootstrap_pair

DEST = ROOT/'results_s06e_ua_hizalama'


def main():
    frozen = read(DEST/'r2/freeze.json')
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    paths = {'control': ROOT/'results_s05_ua_alignment/ngram', 'within_path': DEST/'within_path'}
    runs = {a: read(p/'summary.json') for a,p in paths.items()}
    assert all(s['status'] == 'COMPLETE' for s in runs.values())
    heads = {a: headline(s) for a,s in runs.items()}
    mainrows = {a: rows(p/'context-token-scores.jsonl') for a,p in paths.items()}
    pair = {'MAIN': paired(mainrows['control'], mainrows['within_path'], 'preferred_correct'),
            'observed_MAIN_bootstrap': bootstrap_pair(mainrows['control'], mainrows['within_path'])}
    for a,s in runs.items():
        assert all(sha(ROOT/n) == h for n,h in s['source_hashes'].items())
        count = collections.Counter()
        for r in mainrows[a]:
            count.update(r['metrics'])
        assert len(mainrows[a]) == 3000 and count['candidate_lemma_pos'] == 2888
        assert all(s['context']['counts'][k] == v for k,v in count.items())
    for pool in ['calib','check','reserve']:
        scored = {a: read(p/(pool+'.json')) for a,p in paths.items()}
        for a,r in scored.items():
            count = collections.Counter()
            for row in r['rows']:
                count.update(row['metrics'])
            assert dict(count) == r['counts'] == runs[a][pool]
        pair[pool.upper()] = paired(scored['control']['rows'], scored['within_path']['rows'], 'preferred_correct' if pool == 'reserve' else 'preferred')
    delta = {k: heads['within_path'][k] - heads['control'][k] for k in heads['control']}
    assert sum(pair[p]['net'] for p in ['MAIN','CALIB','CHECK','RESERVE']) == delta['development_index']
    old = read(DEST/'contracts/summary.json')['diagnostics']['control']
    r2 = read(DEST/'r2/contracts.json')
    public = read(DEST/'release-contracts.json')
    assert r2['status'] == public['status'] == 'PASS'
    criteria = {'MAIN_preferred_not_lower': delta['main_preferred'] >= 0,
                'total_wrong_commitments_not_higher': delta['committed_wrong_total'] <= 0,
                'development_index_not_lower': delta['development_index'] >= 0,
                'person_diagnostic_not_lower': r2['agreement']['preferred_correct'] >= old['agreement']['preferred_correct'],
                'segmentation_exact_not_lower': r2['segmentation']['preferred']['exact'] >= old['segmentation']['preferred']['exact'],
                'segmentation_functional_path_not_lower': r2['segmentation']['path_matches'] >= old['segmentation']['path_matches']}
    accepted = all(criteria.values())
    chosen = 'within_path' if accepted else 'control'
    release = {'id': 'S06E-UA-Hizalama-v0.1.1', 'arm': chosen,
               'purpose': 'DEVELOPMENT_RELEASE', 'R2_accepted': accepted,
               'acceptance_criteria': criteria, 'production_default_changed': False,
               'protocol_sha256': sha(ROOT/'S06E-UA-Hizalama-R2-protokol.json'),
               'implementation': 's06e_hizalama.py', 'implementation_sha256': sha(ROOT/'s06e_hizalama.py')}
    save_json(ROOT/'models/s06e-ua-hizalama/release.json', release)
    save_json(DEST/'within_path/parent-main-changes.json', {kind: [
        {'before': mainrows['control'][i], 'after': mainrows['within_path'][i]}
        for i in pair['MAIN'][kind+'_row_indices']] for kind in ['fixed','regressed']})
    save_json(DEST/'within_path/remaining-errors.json', {
        'missing_candidate': [r for r in mainrows['within_path'] if not r['metrics']['candidate_lemma_pos']],
        'selection_with_candidate': [r for r in mainrows['within_path'] if r['metrics']['candidate_lemma_pos'] and not r['metrics']['preferred_correct']]})
    summary = {'status': 'COMPLETE', 'release': release, 'arms': heads, 'delta_R2_minus_control': delta,
               'paired': pair, 'diagnostics': {'control': old, 'within_path': {k:r2[k] for k in ['agreement','segmentation']}},
               'failed_guards_vs_S05': [k for k,v in runs['within_path']['guards_vs_S05'].items() if not v],
               'eligible_all_existing_guards': runs['within_path']['eligible'],
               'frozen_files_unchanged': len(frozen), 'new_training': False, 'new_unseen_test': False,
               'public_contracts': public, 'production_promoted': False}
    save_json(DEST/'release-summary.json', summary)
    report = '# S06E-UA-Hizalama v0.1.1\n\n'
    report += f"Güncel geliştirme sürümü hazır. Başlangıç tabanı **UA + hizalı n-gram**; varsayılan kol **{chosen}**. Yeni şema, model paketi ve iki katmanlı karar API’si bu sürümde aktif. Sözcük/yol denetimlerini ayrı sınayan R1 ve grup içi yol onarımı R2 korunmuş deney kollarıdır.\n\n"
    report += table(['Ölçüt', 'UA + hizalı n-gram / control', 'S06E grup içi yol / within_path', 'Fark'], [
        ['MAIN doğru lemma+tür /3000', heads['control']['main_preferred'], heads['within_path']['main_preferred'], delta['main_preferred']],
        ['MAIN özellik uyumlu kesin temsilci /1613', heads['control']['main_features'], heads['within_path']['main_features'], delta['main_features']],
        ['Geliştirme endeksi', heads['control']['development_index'], heads['within_path']['development_index'], delta['development_index']],
        ['Kesin doğru toplamı', heads['control']['committed_correct_total'], heads['within_path']['committed_correct_total'], delta['committed_correct_total']],
        ['Kesin yanlış toplamı', heads['control']['committed_wrong_total'], heads['within_path']['committed_wrong_total'], delta['committed_wrong_total']],
        ['Çekimser toplamı', heads['control']['abstain_total'], heads['within_path']['abstain_total'], delta['abstain_total']],
        ['Kişi tanılaması /19', old['agreement']['preferred_correct'], r2['agreement']['preferred_correct'], r2['agreement']['preferred_correct']-old['agreement']['preferred_correct']],
        ['Yüzey sınırı tanılaması /14', old['segmentation']['preferred']['exact'], r2['segmentation']['preferred']['exact'], r2['segmentation']['preferred']['exact']-old['segmentation']['preferred']['exact']],
        ['İşlevsel ek yolu tanılaması /14', old['segmentation']['path_matches'], r2['segmentation']['path_matches'], r2['segmentation']['path_matches']-old['segmentation']['path_matches']]]) + '\n\n'
    report += 'MAIN ve Reserve lemma+tür, CALIB/CHECK kanonik tür ve beyan edilmiş özellik uyumu da ölçer. Geliştirme endeksi farklı doğru sayılarını toplar; homojen doğruluk yüzdesi değildir. Bütün havuzlar daha önce görülmüştür. Tanılamalar bağımsız insan etiketli son test değildir.\n\n'
    report += '## Uygulanan onarım\n\n'
    report += 'Ortak şema, gerçekleşme zincirini ve ek kaydı/biçimbirim bağlantılarını doğrular. Kök ile türemiş lemma birbirine zorlanmaz; türemiş lemma henüz çözülmemişse açıkça bilinmeyen kalır. Eğitim ve çalışma zamanı aynı n-gram etiket sözleşmesini kullanır. Paket şema/adaptör/hash uyuşmazlığını reddeder. Kişi, sayı ve iyelik sahibi alanları korunur; açık ek ile analizör varsayımı kaynak düzeyinde henüz bütünüyle ayrılmadığı için bu sınır gizlenmez.\n\n'
    report += '`decision_layers.lemma_pos` ve `decision_layers.morphology` ayrı marjlar, alternatif yollar ve yakın adayların ortak özelliklerini verir. Tek bir model yolunun kalması doğruluk sertifikası olarak sunulmaz; kalibre olasılık alanı boştur. Eski `selected_analysis` lemma+tür grubunun temsilcisi olarak uyumluluk amacıyla korunur.\n\n'
    report += 'R1’de AB04 yol indirimi farklı lemma+tür gruplarının dengesini bozuyordu. R2 bunu her lemma+tür grubunun içindeki işlevsel yol rekabetiyle sınırlar; grubun en yüksek toplam yerel puanını ortak bir kaydırmayla korur. Bu bir sözcük listesi veya yeni eğitim değildir. Cümle geçişleri ve ilişkiler değişebileceğinden bütün cümlenin lemma tercihinin sabit kalacağı iddia edilmez.\n\n'
    report += 'R2, `Senin çocuğun uyudu` ve `Senin çocukların uyudu` tanılamalarını düzeltirken `Çocuk güle güle geldi` için R1’de kaybolan ikinci yineleme yolunu geri getiriyor. `Ben çocuğum`, `Ben küçüğüm` ve `Onların çocukları uyudu` tanılamaları kalıyor. Aday kapsamı halen 2888/3000; 112 uyuşmazlık bu sürümde sözlük/etiket müdahalesiyle kapatılmış değildir.\n\n'
    report += '## Seçim kararı\n\n'
    report += table(['R2 önceden belirlenen koşul', 'Geçti'], list(criteria.items())) + '\n\n'
    report += ('R2 bütün bu geliştirme koşullarını geçtiği için yeni sürümün varsayılanı seçildi.\n\n' if accepted else
               'R2 bütün geliştirme koşullarını karşılamadı; kabul eşiği sonuca göre gevşetilmedi. Şema ve karar API’si içeren UA + hizalı n-gram kontrolü varsayılan kaldı. R2 `--arm within_path` ile ayrı araştırma kolu olarak kullanılabilir.\n\n')
    report += 'R2’nin başarısız S05 korumaları: ' + (', '.join(summary['failed_guards_vs_S05']) or 'yok') + '. Bütün S05/S04/S02 korumalarına uygunluk: **' + str(runs['within_path']['eligible']) + '**. Eski üretim varsayılanı değiştirilmedi.\n\n'
    report += table(['Havuz', 'Düzelen', 'Yeni yanlış tercih', 'Net'], [[p,pair[p]['fixed'],pair[p]['regressed'],pair[p]['net']] for p in ['MAIN','CALIB','CHECK','RESERVE']]) + '\n\n'
    ci = pair['observed_MAIN_bootstrap']['delta_pp_95']
    report += f"MAIN farkının gözlenen 96 belgede eşli bootstrap %95 aralığı {ci[0]:+.3f}…{ci[1]:+.3f} yüzde puan. Bu bağımsız son test veya sıfır risk garantisi değildir.\n\n"
    report += '## Doğrulama ve kullanım\n\n'
    report += '79.499 TRAIN adayı ortak şemadan ve kayıt/biçimbirim bağlantı denetiminden geçti. 3278 eğitim cümlesinin bütün n-gram sayımları yeniden üretildi. 25 küçük grafikte tam numaralandırma ile dinamik programlama ve aday marjları aynı sonucu verdi. Kontrol kolunda 96 MAIN belgesinin 3523 tokenı ve cümle puanları birebir tekrarlandı. R2’de 104 grup maksimumu, 25 cümle puanı ve tam CHECK değerlendirmesi bağımsız doğrulandı. Yeni halka açık API, iki kolun 12 cümle çıktısını değiştirmeden tekrarlandı; sözcük görünümü kısaltması aday önbelleğini değiştirmedi.\n\n'
    report += '```powershell\npython -X utf8 s06e_hizalama.py "Senin çocuğun uyudu." --output analiz-s06e.json\npython -X utf8 s06e_hizalama.py "Senin çocuğun uyudu." --arm within_path --output analiz-s06e-r2.json\npython -X utf8 s06e_hizalama.py "çocuğum" --word --output sozcuk-s06e.json\n```\n\n'
    report += 'Python API: `from s06e_hizalama import make_runtime`; `rt = make_runtime()`; `rt.analyze_sentence(metin)` veya `rt.analyze_word(sozcuk)`. İsteğe bağlı `n_best` yalnız sözcük çıktısını kısaltır ve kesilme durumu açıkça bildirilir.\n\n'
    report += '[R1 karşılaştırması](S06E-UA-Hizalama-degerlendirmesi.md), [R2 protokolü](S06E-UA-Hizalama-R2-protokol.json), [tam güncel sonuç](results_s06e_ua_hizalama/release-summary.json), [R2 düzelen/bozulan kayıtlar](results_s06e_ua_hizalama/within_path/parent-main-changes.json), [kalan hatalar](results_s06e_ua_hizalama/within_path/remaining-errors.json).\n'
    (ROOT/'S06E-UA-Hizalama-v0.1.1-degerlendirmesi.md').write_text(report, encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ['paired','diagnostics']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
