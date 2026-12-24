"""Apply the frozen S06E development rule and retain all regressions."""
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

DEST = ROOT / 'results_s06e_ua_hizalama'
NAMES = {'control': 'UA + hizalı n-gram', 'word': 'S06E sözcük denetimi',
         'path': 'S06E yol denetimi', 'both': 'S06E sözcük + yol denetimi'}


def main():
    frozen = read(DEST / 'freeze.json')
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    paths = {'control': ROOT / 'results_s05_ua_alignment/ngram',
             **{a: DEST / a for a in ['word', 'path', 'both']}}
    runs = {a: read(p/'summary.json') for a, p in paths.items()}
    assert all(s['status'] == 'COMPLETE' for s in runs.values())
    heads = {a: headline(s) for a, s in runs.items()}
    records = {a: rows(p/'context-token-scores.jsonl') for a, p in paths.items()}
    contracts = read(DEST / 'contracts/summary.json')
    assert contracts['status'] == 'PASS' and contracts['cached_MAIN_docs_replayed'] == 96
    comparisons = {}
    for a, s in runs.items():
        assert all(sha(ROOT / n) == h for n, h in s['source_hashes'].items())
        counts = collections.Counter()
        for r in records[a]:
            counts.update(r['metrics'])
        assert len(records[a]) == 3000
        assert all(s['context']['counts'][k] == v for k, v in counts.items())
        assert counts['candidate_lemma_pos'] == 2888
        if a == 'control':
            continue
        comparison = paired(records['control'], records[a], 'preferred_correct')
        comparisons[a] = {'MAIN': comparison, 'observed_MAIN_bootstrap': bootstrap_pair(records['control'], records[a]),
                           'delta': {k: heads[a][k] - heads['control'][k] for k in heads[a]},
                           'failed_guards_vs_S05': [k for k, v in s['guards_vs_S05'].items() if not v]}
        save_json(DEST/a/'parent-main-changes.json', {kind: [
            {'before': records['control'][i], 'after': records[a][i]}
            for i in comparison[kind+'_row_indices']] for kind in ['fixed', 'regressed']})
        save_json(DEST/a/'remaining-errors.json', {
            'missing_candidate': [r for r in records[a] if not r['metrics']['candidate_lemma_pos']],
            'selection_with_candidate': [r for r in records[a] if r['metrics']['candidate_lemma_pos'] and not r['metrics']['preferred_correct']]})
    for pool in ['calib', 'check', 'reserve']:
        data = {}
        for a, p in paths.items():
            result = read(p/(pool+'.json'))
            count = collections.Counter()
            for r in result['rows']:
                count.update(r['metrics'])
            assert dict(count) == result['counts'] == runs[a][pool]
            data[a] = result['rows']
            del result
        for a in comparisons:
            comparisons[a][pool.upper()] = paired(data['control'], data[a], 'preferred_correct' if pool == 'reserve' else 'preferred')
    for a, c in comparisons.items():
        assert sum(c[p]['net'] for p in ['MAIN', 'CALIB', 'CHECK', 'RESERVE']) == c['delta']['development_index']
    candidates = [a for a in comparisons if heads[a]['committed_wrong_total'] <= heads['control']['committed_wrong_total']
                  and heads[a]['main_preferred'] >= heads['control']['main_preferred']]
    chosen = sorted(candidates, key=lambda a: (-heads[a]['development_index'], heads[a]['committed_wrong_total'], a))[0] if candidates else 'control'
    default = {'id': 'S06E-UA-Hizalama-v0.1.0', 'arm': chosen,
               'purpose': 'DEVELOPMENT_RUNTIME_DEFAULT_ONLY', 'production_default_changed': False,
               'protocol_sha256': sha(ROOT/'S06E-UA-Hizalama-protokol.json'),
               'guards_all_passed': runs[chosen]['eligible']}
    save_json(ROOT/'models/s06e-ua-hizalama/development-default.json', default)
    summary = {'status': 'COMPLETE', 'version': 'S06E-UA-Hizalama-v0.1.0', 'arms': heads,
               'comparisons': comparisons, 'development_default': chosen,
               'eligible_development_arms': candidates,
               'eligible_all_existing_guards': {a: s['eligible'] for a, s in runs.items()},
               'diagnostics': contracts['diagnostics'], 'new_training': False,
               'new_unseen_test': False, 'production_promoted': False,
               'remaining_MAIN': {'candidate_mismatches': 112, 'selection_errors': 2888 - heads[chosen]['main_preferred']},
               'independent_new_CHECK_blocks': sum(runs[a]['independent_check_objective_blocks'] for a in comparisons),
               'frozen_files_unchanged': len(frozen), 'protocol_sha256': default['protocol_sha256']}
    save_json(DEST/'final-summary.json', summary)
    report = '# S06E-UA-Hizalama v0.1.0\n\n'
    report += f"Geliştirme tabanı UA + hizalı n-gramdır. Sürümün yeni geliştirme varsayılanı **{chosen} — {NAMES[chosen]}** olarak, deneyden önce ilan edilen kuralla seçildi. Eski üretim varsayılanı değiştirilmedi. Yeni syntax/relation/hard-negative eğitimi veya yeni UA fit’i yapılmadı.\n\n"
    report += table(['Kol', 'MAIN /3000', 'CALIB /2972', 'CHECK /2711', 'Reserve /1340', 'Geliştirme endeksi', 'Kesin doğru', 'Kesin yanlış', 'Çekimser', 'Kişi /19'], [
        [NAMES[a], h['main_preferred'], runs[a]['calib']['preferred'], runs[a]['check']['preferred'], runs[a]['reserve']['preferred_correct'],
         h['development_index'], h['committed_correct_total'], h['committed_wrong_total'], h['abstain_total'],
         contracts['diagnostics'][a]['agreement']['preferred_correct']] for a, h in heads.items()]) + '\n\n'
    report += 'Bütün havuzlar daha önce görülmüş geliştirme verileridir. MAIN/Reserve lemma+tür eşleşmesi; CALIB/CHECK kanonik tür ve beyan edilen özellik uyumu da içerir. Geliştirme endeksi bu farklı doğru sayılarını toplar, homojen doğruluk yüzdesi değildir. Kontrolün 96 MAIN belgesindeki bütün kararları ve cümle puanları yeni çekirdekte birebir tekrarlandı; eski tam ölçümler bu eşitlik denetiminden sonra kullanıldı.\n\n'
    report += '## Uygulanan mimari değişiklikler\n\n'
    report += '1. `analysis_schema_s06e.py` aday kimliği, kök/çıkış türü, özellik biçimi ve gerçekleşme zincirini doğrular. Türemiş sözlüksel lemma henüz çözülmemişse boş ve açık durumlu bırakır; eski lemma veya altın etiketi değiştirmez. Kişi ile iyelik sahibi özellikleri ayrı kalır. Kaynak özelliklerin açık ekten mi varsayımdan mı geldiği mevcut analizörde tam ayrılmadığı için bu sınırlama açıkça kaydedilir.\n'
    report += '2. N-gramın eğitim izdüşümü ve yeni çözücü aynı sürümlü etiket işlevini kullanır. 3278 TRAIN cümlesinin 35187 tokenı, 406 MWT ve 134 nominal Case izdüşümüyle kayıtlı R2 sayımlarını birebir üretir. UA ve AB04 eski özellik adaptörleriyle uyumlu, hash doğrulamalı pakette tutulur; sessiz model karıştırma engellenir.\n'
    report += '3. `decision_layers.lemma_pos` ve `decision_layers.morphology` ayrı grup marjları ve alternatifler gösterir. Bütün adayların aynı elde tutulan konfigürasyonlardaki max-marginal puanları dışarı açılır. `MODEL_PREFERRED` model ayrışmasıdır; kalibre olasılık veya dilsel kesinlik değildir. Eski `context_decision.selected_analysis` uyumluluk için lemma+tür temsilcisi olarak korunur.\n'
    report += '4. AB04 sözcük W ve morfolojik yol P kanalları ayrı denetlenir. Ek referans aynı UA, n-gram ve planlayıcıyı AB04 katkısı sıfırken çalıştırır. Referansla çelişen kanala, mevcut tau=1 ile `1/(1+gap)` yumuşak indirimi uygulanır. Önceki çatışma katsayısı da korunur. Hiçbir kanal büyütülmez; referans kararı veya ilişkileri son çözüme zorla kopyalanmaz. Son çözücü değişen puanlarla yeniden plan üretir.\n\n'
    report += 'Bu sürümde AB04’ün hizalı sayım dosyası kullanılmadı; önceki S05 sayımları korunarak yalnız çatışma hesabı değiştirildi. Control, W, P ve W+P kolları yeni etkinin ayrı ölçülmesini sağlar.\n\n'
    report += table(['Kontrole göre', 'Havuz', 'Düzelen', 'Yeni yanlış tercih', 'Net'], [
        [a, p, c[p]['fixed'], c[p]['regressed'], c[p]['net']] for a, c in comparisons.items()
        for p in ['MAIN', 'CALIB', 'CHECK', 'RESERVE']]) + '\n\n'
    report += '## Kalan sorunlar ve gerilemeler\n\n'
    report += 'Yol denetimi `Senin çocuğun uyudu` ve `Senin çocukların uyudu` örneklerini düzeltip kişi tanılamasını 14/19 → 16/19 yaptı. `Ben çocuğum`, `Ben küçüğüm`, `Onların çocukları uyudu` tanılamaları halen beklenen yolu seçmiyor. Bunlar önceden yazılmış tanılamalardır; bağımsız dilbilimsel altın standart sayılmaz.\n\n'
    report += 'Yol/W+P kollarında `Çocuk güle güle geldi` cümlesindeki ikinci `güle` için beklenen yineleme zarf-fiili yolu kayboldu. Görünen `gül+e` sınırı aynı kaldı: 14 tokenın yüzey sınırı doğruluğu 10/14; işlevsel yol doğruluğu kontrolün 8/14 değerinden 7/14’e indi. Bölümleme ve morfolojik işlevin ayrı ölçülmesi bu gerilemeyi görünür kılıyor.\n\n'
    report += f"Seçilen geliştirme kolunda ana havuzda **112 aday eşleşme eksiği + {summary['remaining_MAIN']['selection_errors']} aday mevcutken yanlış tercih** var. Aday üretimi ve sözlük bu sürümde değişmedi. Önceki 64 tür / 46 lemma / 2 analizsiz yüzey ayrımı henüz bağımsız karara bağlanmadı.\n\n"
    report += table(['Kol', 'S05 korumaları', 'Başarısız S05 ölçütleri', 'Bütün eski korumalara uygun'], [
        [a, f"{sum(s['guards_vs_S05'].values())}/{len(s['guards_vs_S05'])}",
         ', '.join(k for k, v in s['guards_vs_S05'].items() if not v) or 'yok', s['eligible']] for a, s in runs.items()]) + '\n\n'
    report += 'Kalan iş: yineleme gibi yapısal bağlam izinlerinin yol denetimiyle etkileşimini düzeltmek; aday eksiklerini referans/sözlük/temsil nedeni açısından karara bağlamak; ek yolu güvenini yeni bir kalibrasyon ve görülmemiş son testle ölçmek. Bu v0.1.0 bütün mimari planın tamamlandığı veya yüzde 100 doğruluğa ulaşıldığı anlamına gelmez.\n\n'
    report += '## Doğrulama\n\n'
    report += f"{contracts['TRAIN_candidates_validated']} TRAIN adayı şema doğrulamasını geçti. {contracts['brute_force_DP_graphs']} küçük grafikte dinamik programlamanın optimumu ve bütün aday max-marginal puanları tam numaralandırmayla karşılaştırıldı. {contracts['integration_sentences']} entegrasyon ve {contracts['independent_integration_objective_blocks']} bağımsız puan toplamı kontrolü geçti. {summary['independent_new_CHECK_blocks']} yeni CHECK bloğunun son puanı bağımsız hesaplandı. {len(frozen)} dondurulmuş dosya korundu. Bozuk model hash’i, adaptör/şema uyuşmazlığı ve hatalı analiz girdileri reddedildi; eski kararlar yeni API’nin ek alanları yüzünden değiştirilmedi.\n\n"
    report += '```powershell\npython -X utf8 s06e.py "Senin çocuğun uyudu." --output analiz-s06e.json\npython -X utf8 s06e.py "çocuğum" --word --output sozcuk-s06e.json\npython -X utf8 s06e.py "Çocuk güle güle geldi." --arm control\n```\n\n'
    report += '[Protokol](S06E-UA-Hizalama-protokol.json), [tam sonuç](results_s06e_ua_hizalama/final-summary.json), [paket sözleşmesi](models/s06e-ua-hizalama/bundle.json), [doğrulama](results_s06e_ua_hizalama/contracts/summary.json).\n'
    (ROOT/'S06E-UA-Hizalama-degerlendirmesi.md').write_text(report, encoding='utf-8')
    print(json.dumps({k: v for k, v in summary.items() if k not in ['comparisons', 'diagnostics']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
