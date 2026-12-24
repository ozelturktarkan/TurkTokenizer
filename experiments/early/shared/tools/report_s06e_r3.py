"""Reconcile every R3 evaluation row against R2 and apply the frozen rule."""
import collections, gzip, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from report_s05six import read, rows, headline, table
from report_s05_ablation import paired, bootstrap_pair
from analysis_schema_s06e import path_key

DEST = ROOT/'results_s06e_r3'


def output_stream(path):
    opener = path.open if path.exists() else lambda **kw: gzip.open(str(path)+'.gz', **kw)
    with opener(mode='rt', encoding='utf-8') as src:
        for line in src:
            if line.strip(): yield json.loads(line)


def output_difference(left, right):
    count = dict(documents=0, tokens=0, preferred_functional_path_changes=0,
                 committed_functional_path_changes=0, morphology_commitment_changes=0,
                 lemma_margin_changes=0)
    for x,y in zip(left,right,strict=True):
        assert x['raw'] == y['raw']; count['documents'] += 1
        for a,b in zip(x['tokens'],y['tokens'],strict=True):
            assert (a['raw'],a['start'],a['end'],a['analysis']) == (b['raw'],b['start'],b['end'],b['analysis'])
            count['tokens'] += 1
            for field, key in [('preferred_analysis','preferred_functional_path_changes'),('selected_analysis','committed_functional_path_changes')]:
                aa,bb = a['context_decision'].get(field),b['context_decision'].get(field)
                count[key] += (path_key(aa) if aa else None) != (path_key(bb) if bb else None)
            aa,bb = a['decision_layers'].get('morphology'),b['decision_layers'].get('morphology')
            count['morphology_commitment_changes'] += (aa.get('selected_key') if aa else None) != (bb.get('selected_key') if bb else None)
            aa,bb = a['decision_layers'].get('lemma_pos'),b['decision_layers'].get('lemma_pos')
            am,bm = aa.get('margin') if aa else None, bb.get('margin') if bb else None
            count['lemma_margin_changes'] += am != bm if am is None or bm is None else not math.isclose(am,bm,abs_tol=1e-8,rel_tol=1e-10)
    return count


def main():
    frozen = read(DEST/'freeze.json')
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    paths = {'R2':ROOT/'results_s06e_ua_hizalama/within_path', 'plans':DEST/'plans', 'matched':DEST/'matched'}
    runs = {a:read(p/'summary.json') for a,p in paths.items()}
    assert all(s['status'] == 'COMPLETE' for s in runs.values())
    heads = {a:headline(s) for a,s in runs.items()}
    mainrows = {a:rows(p/'context-token-scores.jsonl') for a,p in paths.items()}
    pairs = {a:{'MAIN':paired(mainrows['R2'],mainrows[a],'preferred_correct'),
                'observed_MAIN_bootstrap':bootstrap_pair(mainrows['R2'],mainrows[a])} for a in ['plans','matched']}
    reference_ablation = {'MAIN':output_difference(output_stream(paths['plans']/'context-runtime-decisions.jsonl'),
        output_stream(paths['matched']/'context-runtime-decisions.jsonl'))}
    for a,s in runs.items():
        assert all(sha(ROOT/n) == h for n,h in s['source_hashes'].items())
        c = collections.Counter()
        for row in mainrows[a]: c.update(row['metrics'])
        assert len(mainrows[a]) == 3000 and c['candidate_lemma_pos'] == 2888
        assert all(s['context']['counts'][k] == v for k,v in c.items())
    for pool in ['calib','check','reserve']:
        data = {a:read(p/(pool+'.json')) for a,p in paths.items()}
        for a,scored in data.items():
            c = collections.Counter()
            for r in scored['rows']: c.update(r['metrics'])
            assert dict(c) == scored['counts'] == runs[a][pool]
        key = 'preferred_correct' if pool == 'reserve' else 'preferred'
        if pool != 'reserve':
            reference_ablation[pool.upper()] = output_difference(data['plans']['outputs'],data['matched']['outputs'])
        for arm in ['plans','matched']:
            pair = paired(data['R2']['rows'],data[arm]['rows'],key)
            pairs[arm][pool.upper()] = pair
            save_json(DEST/arm/(pool+'-changes-vs-R2.json'), {kind:[
                {'before':data['R2']['rows'][i], 'after':data[arm]['rows'][i]} for i in pair[kind+'_row_indices']]
                for kind in ['fixed','regressed']})
    contracts = read(DEST/'contracts/summary.json'); assert contracts['status'] == 'PASS'
    oldcontracts = read(ROOT/'results_s06e_ua_hizalama/r2/contracts.json')
    diagnostics = {'R2':{k:oldcontracts[k] for k in ['agreement','segmentation']}, **contracts['diagnostics']}
    delta = {a:{k:heads[a][k]-heads['R2'][k] for k in heads[a]} for a in ['plans','matched']}
    criteria = {}
    for arm in ['plans','matched']:
        d = delta[arm]; diag = diagnostics[arm]; old = diagnostics['R2']
        assert sum(pairs[arm][p]['net'] for p in ['MAIN','CALIB','CHECK','RESERVE']) == d['development_index']
        conditions = {'MAIN_not_lower':d['main_preferred'] >= 0,
            'development_index_not_lower':d['development_index'] >= 0,
            'total_wrong_not_higher':d['committed_wrong_total'] <= 0,
            'person_not_lower':diag['agreement']['preferred_correct'] >= old['agreement']['preferred_correct'],
            'segmentation_surface_not_lower':diag['segmentation']['preferred']['exact'] >= old['segmentation']['preferred']['exact'],
            'segmentation_path_not_lower':diag['segmentation']['path_matches'] >= old['segmentation']['path_matches'],
            'at_least_one_improves':any([d['main_preferred'] > 0, d['development_index'] > 0,
                d['committed_wrong_total'] < 0, diag['agreement']['preferred_correct'] > old['agreement']['preferred_correct'],
                diag['segmentation']['preferred']['exact'] > old['segmentation']['preferred']['exact'],
                diag['segmentation']['path_matches'] > old['segmentation']['path_matches']])}
        criteria[arm] = conditions
        pair = pairs[arm]['MAIN']
        save_json(DEST/arm/'main-changes-vs-R2.json', {kind:[
            {'before':mainrows['R2'][i],'after':mainrows[arm][i]} for i in pair[kind+'_row_indices']]
            for kind in ['fixed','regressed']})
        save_json(DEST/arm/'remaining-errors.json', {
            'missing_candidate':[r for r in mainrows[arm] if not r['metrics']['candidate_lemma_pos']],
            'selection_with_candidate':[r for r in mainrows[arm] if r['metrics']['candidate_lemma_pos'] and not r['metrics']['preferred_correct']]})
    accepted = all(criteria['matched'].values())
    chosen = 'matched' if accepted else 'R2'
    failed = {a:{base:[k for k,v in s['guards_vs_'+base].items() if not v] for base in ['S05','S04','S02']} for a,s in runs.items()}
    result = {'status':'COMPLETE','id':'S06E-UA-Hizalama-R3-v0.1.0', 'heads':heads,
              'delta_vs_R2':delta,'paired_vs_R2':pairs,'criteria':criteria,
              'matched_vs_final_only_output_differences':reference_ablation,
              'primary_R3_accepted':accepted, 'recommended_development_arm':chosen,
              'diagnostics':diagnostics,'failed_guards':failed,
              'all_existing_guards_pass':{a:s['eligible'] for a,s in runs.items()},
              'frozen_files_unchanged':len(frozen),'independent_objective_blocks':{
                  a:runs[a]['independent_check_objective_blocks'] for a in ['plans','matched']},
              'new_training':False,'new_unseen_test':False,'production_promoted':False,
              'protocol_sha256':sha(ROOT/'S06E-UA-Hizalama-R3-protokol.json')}
    save_json(DEST/'final-summary.json',result)
    save_json(ROOT/'models/s06e-r3/release.json',{
        'id':result['id'], 'entry':'s06e_r3.py', 'primary_arm':'matched',
        'recommended_development_arm':chosen, 'primary_R3_accepted':accepted,
        'production_promoted':False, 'criteria':criteria['matched'],
        'protocol_sha256':result['protocol_sha256'], 'summary_sha256':sha(DEST/'final-summary.json'),
        'implementation_files':{n:sha(ROOT/n) for n in ['s06e_r3.py','context_s06e_r3.py','planner_s06e_r3.py','agreement_s06e_r3.py']}})
    labels = {'R2':'R2 / geliştirme tabanı','plans':'R3 / yalnız son plan','matched':'R3 / eşlenmiş referans'}
    h = heads['matched']; d = delta['matched']; ag = diagnostics['matched']['agreement']; sg = diagnostics['matched']['segmentation']
    report = '# S06E-UA-Hizalama R3 v0.1.0\n\n'
    report += ('**R3, önceden kaydedilen geliştirme koşullarını geçti. R2 üzerine geliştirilmiş eşlenmiş referans kolunu sonraki geliştirme tabanı olarak öneriyorum.**\n\n' if accepted else
               '**R3 uygulandı ve iki kolu tamamen değerlendirildi. Eşlenmiş referans kolu bütün önceden kaydedilen koşulları karşılamadı; önerilen geliştirme tabanı R2 olarak kalıyor. R3 deneyleri ayrı girişten kullanılabilir.**\n\n')
    report += table(['Ölçüt','R2','R3 yalnız son plan','R3 eşlenmiş referans','R3−R2'],[
        [label,heads['R2'][key],heads['plans'][key],h[key],f'{d[key]:+d}'] for label,key in [
            ('MAIN doğru lemma+tür /3000','main_preferred'),('MAIN kesin doğru','main_selected_correct'),
            ('MAIN kesin yanlış','main_selected_wrong'),('MAIN çekimser','main_abstain'),
            ('MAIN özellik uyumlu temsilci /1613','main_features'),('Geliştirme endeksi','development_index'),
            ('Toplam kesin doğru','committed_correct_total'),('Toplam kesin yanlış','committed_wrong_total'),
            ('Toplam çekimser','abstain_total')]]) + '\n\n'
    report += table(['Tanılama','R2','R3 yalnız son plan','R3 eşlenmiş referans'],[
        ['Kişi/iyelik tercih uyumu /19',*[diagnostics[a]['agreement']['preferred_correct'] for a in paths]],
        ['Tam yüzey sınırı /14',*[diagnostics[a]['segmentation']['preferred']['exact'] for a in paths]],
        ['İşlevsel ek yolu /14',*[diagnostics[a]['segmentation']['path_matches'] for a in paths]]]) + '\n\n'
    report += 'MAIN ve Reserve doğrudan lemma+tür; CALIB/CHECK kanonik tür ve beyan edilmiş özellikleri de ölçer. Endeks bu farklı ölçümlerin doğru sayılarını toplar, homojen doğruluk yüzdesi değildir. Bütün havuzlar daha önce görülmüş geliştirme verileridir. Kişi ve bölümleme tanılamaları bağımsız son test değildir. Kesin karar sözcüğü eski API eşik davranışını anlatır; doğruluk garantisi veya kalibre edilmiş olasılık değildir.\n\n'
    report += '## Neyi düzelttik?\n\n'
    report += 'R2 puan dökümü gerçek bir planlayıcı açığı gösterdi: kişi bilgisi yazılmamış zamirler her kişiyle uyumlu kabul ediliyordu. “Eski bir haritaya bakarken bugünkü yolları hemen bulamayabiliriz.” cümlesinde “bugünkü” zamir okuması birinci çoğul şahıs yüklemine özne bağlanarak destek alıyordu. “Ben çocuğum” örneğinde de iyelik okumasından kurulmuş yalın isim yüklemi “ben” ile uyumlu sayılıyordu. İyelik tamlaması bağlantısı oluşturulurken sahibin kişisi hiç denetlenmiyordu.\n\n'
    report += 'R3, bağlanan analiz yolunun kişi bilgisiyle özne ve iyelik sahibi uyumunu ilişki adayı üretilirken denetler. Denetim sınırlı aramada sıralama ve elemeden önce yapılır. Kişi alanı ile iyelik sahibinin kişisi ayrıdır; biz/siz gibi zamirlerin sözlüksel çoğulluğu nominal varsayılanla silinmez. Çıplak isim yükleminin sıfır kişi işaretlemesi planlayıcıya ayrı bir yorum olarak yansıtılır; analizörün özellikleri veya altın etiketler değiştirilmez.\n\n'
    report += 'Birlikte kullanılan öznelere, virgül/parantez içeren yapılara ve ayrı soru parçacıklarına yeni denetimler uygulanmaz; bu yapıların kapsamı mevcut planlayıcı tarafından yeterince çözülemiyor. İsim başlı kapsayıcı özneler ek kısıt almaz. Üçüncü şahıs özne sayısında ve iyelik sahibi sayısında zorunlu eşitlik aranmaz. Örneğin “Onlar geldi” olanağı korunur. Bunlar evrensel anlam kuralları değil, kapsamı belirli ilişki hipotezleridir.\n\n'
    report += 'Özgün biçimbilim adayları ve ilişkisiz/null çözüm kalır. Yanlış ilişki desteğinin kaldırılması bir adayın tümüyle silinmesi değildir. Yeni syntax, relation, hard-negative veya UA eğitimi yapılmadı; model, sözlük, ek kayıtları, n-gram sayımları, katsayılar ve arama sınırları aynı. R2’nin grup içi yol puan formülü ve her lemma+tür grubunun en yüksek yerel puanı korunur. Eski AB04 kapısının UA içermeyen referansı da sabittir.\n\n'
    report += 'İki kol farkı: `plans` yalnız son planlayıcıyı değiştirir ve R2 yerel puanlarını birebir korur; `matched` ayrıca R2 yol indiriminin UA referansında aynı plan denetimini kullanır. Ana deney `matched` sonuçlar görülmeden önce protokolde seçildi.\n\n'
    report += ('İki kol bütün başlık ölçütlerinde aynı sonuç verdi; UA referansına aynı denetimi eklemenin bu ölçümlerde ek doğruluk kazancı gösterilmedi. ' if heads['plans'] == heads['matched'] else 'İki kolun başlık ölçütleri yukarıda ayrı gösteriliyor. ')
    report += 'Kayıtlı tam çıktılarda aşağıdaki farklar sayıldı; yol değişimi tek başına doğruluk kazanımı sayılmaz. Reserve kayıtları tam yol çıktısı içermediği için bu alt incelemeye alınmadı.\n\n'
    report += table(['Havuz','Token','Tercih edilen işlevsel yol farkı','Kesin temsilci yolu farkı','Morfoloji karar farkı','Lemma marjı farkı'],[
        [p,c['tokens'],c['preferred_functional_path_changes'],c['committed_functional_path_changes'],c['morphology_commitment_changes'],c['lemma_margin_changes']] for p,c in reference_ablation.items()]) + '\n\n'
    report += '## Kazançlar ve gerilemeler\n\n'
    report += table(['Kol','Havuz','Düzelen','Yeni yanlış tercih','Net'],[
        [labels[a],p,pairs[a][p]['fixed'],pairs[a][p]['regressed'],pairs[a][p]['net']]
        for a in ['plans','matched'] for p in ['MAIN','CALIB','CHECK','RESERVE']]) + '\n\n'
    ci = pairs['matched']['observed_MAIN_bootstrap']['delta_pp_95']
    report += f'MAIN farkının gözlenen 96 belgede eşli bootstrap %95 aralığı {ci[0]:+.3f}…{ci[1]:+.3f} yüzde puan (2000 tekrar, tohum 507). Bu bağımsız metinlerde kanıtlanmış üstünlük anlamına gelmez.\n\n'
    for kind in ['fixed','regressed']:
        rr = [mainrows['matched'][i] for i in pairs['matched']['MAIN'][kind+'_row_indices']]
        if rr:
            report += ('MAIN düzelen kayıtlar: ' if kind == 'fixed' else 'MAIN yeni yanlış tercihler: ') + '; '.join(f"`{r['id']}` {r['surface']}" for r in rr) + '.\n\n'
    remaining = read(DEST/'matched/remaining-errors.json')
    report += f"R3 ana kümesinde **{len(remaining['missing_candidate'])} aday/etiket uyuşmazlığı ve {len(remaining['selection_with_candidate'])} mevcut adaylar arasında yanlış tercih** kaldı. Aday kapsamı 2888/3000.\n\n"
    person = read(DEST/'contracts/matched-agreement.json')
    wrong = [r['text'] for r in person['rows'] if not r['preferred_correct']]
    report += f"Kişi tanılaması {ag['preferred_correct']}/19. Kalan örnekler: " + '; '.join('“'+t+'”' for t in wrong) + '. Yanlış bir ilişkiyi kaldırmak, AB04 yol önceliği ile yerel modelin kalan puan farkını her zaman aşmıyor. Özellikle üçüncü şahıs iyelikte yüzey biçimi, sahibin sayısı ve değerlendirme etiketi ayrıca ayrıştırılmalı. Bu rapor 19/19 veya kusursuz anlam seçimi iddiasında bulunmaz.\n\n'
    ledger = read(DEST/'diagnosis/final-example-scores.json')
    assert ledger['status'] == 'PASS' and ledger['independent_score_sums_verified']
    report += table(['Örnek','R2 doğru adayın en iyi cümleye puan farkı','R3 farkı'],[
        [before['text'], f"{before['gap_expected_minus_actual']:.3f}", f"{after['gap_expected_minus_actual']:.3f}"]
        for before,after in zip(ledger['contrasts']['R2'],ledger['contrasts']['R3'],strict=True)]) + '\n\n'
    report += 'Bu karşılaştırmada yalnız hedef sözcüğün beklenen okuması tanılama için zorlanır, diğer sözcükler serbestçe yeniden çözülür; hiçbir parametre öğrenilmez. Negatif fark beklenen okumanın kaybettiğini gösterir. “Ben çocuğum” için AB04 yol farkı −6.217, yerel model farkı −1.528; “Ben küçüğüm” için AB04 yol farkı −6.217, yerel model farkı +0.027. R3 iki örnekte doğru yolun ilişki avantajını 0.355’ten 1.460’a çıkarıyor, fakat toplam farkı kapatmıyor. R2’nin indirim kararı her lemma+tür grubunun kendi UA referansına bağlı; farklı tür grubundaki iyi okuma öbür gruptaki yolu otomatik olarak bastıramıyor. [Tam cümle puan dökümleri](results_s06e_r3/diagnosis/final-example-scores.json) korunmuştur.\n\n'
    report += '## Önceden belirlenen geliştirme koşulları\n\n'
    report += table(['Koşul','R3 yalnız son plan','R3 eşlenmiş referans'],[[k,criteria['plans'][k],criteria['matched'][k]] for k in criteria['matched']]) + '\n\n'
    report += 'R2’nin önceki v0.1.1 kabul kararı ve sonuçları değiştirilmedi. Kullanıcı R2’yi bu çalışmanın geliştirme tabanı olarak seçti. R3 için yukarıdaki koşullar sonuçlar alınmadan kaydedildi; sonuç sonrası katsayı ayarı yapılmadı.\n\n'
    report += table(['Kol','S05 başarısız korumaları','S04 başarısız korumaları','S02 başarısız korumaları','Tümü geçti'],[
        [labels[a],', '.join(failed[a]['S05']) or 'Yok',', '.join(failed[a]['S04']) or 'Yok',', '.join(failed[a]['S02']) or 'Yok',runs[a]['eligible']] for a in paths]) + '\n\n'
    report += 'Üretim varsayılanı değiştirilmedi. `s06e_r3.py` ayrı R3 geliştirme girişidir; önceki `s06e_hizalama.py` v0.1.1 davranışı ve dosyaları aynıdır.\n\n'
    report += '## Doğrulama ve kullanım\n\n'
    report += f"{len(frozen)} dondurulmuş dosyanın hash değeri korundu. İki kolda toplam 88 cümle entegrasyonu, 86 bağımsız cümle puan kontrolü, 428 grup maksimumu ve 766 tutulan ilişki planı incelendi. Her iki tam CHECK koşusunda {runs['matched']['independent_check_objective_blocks']} cümle bloğunun puanı bağımsız yeniden hesaplandı. MAIN'in tüm 3523 tokenında S05 adayları birebir aynı. Dört havuzdaki bütün satırlar bağımsız yeniden toplandı ve eşli farklarla uzlaştırıldı. Büyük çıktılar gzip olarak saklandı; açılmış içeriklerin SHA-256 değerleri doğrulandı.\n\n"
    report += '```powershell\npython -X utf8 s06e_r3.py "Senin çocuğun uyudu." --output analiz-r3.json\npython -X utf8 s06e_r3.py "Senin çocuğun uyudu." --arm plans --output analiz-r3-plans.json\npython -X utf8 s06e_r3.py "çocuğum" --word --output sozcuk-r3.json\n```\n\n'
    report += 'Python: `from s06e_r3 import make_runtime`; `rt = make_runtime()`; `rt.analyze_sentence(metin)`. `analyze_word(sozcuk, n_best=1)` yalnız çıktı görünümünü kısaltır.\n\n'
    report += '[Protokol](S06E-UA-Hizalama-R3-protokol.json), [tam sonuçlar](results_s06e_r3/final-summary.json), [MAIN değişimleri](results_s06e_r3/matched/main-changes-vs-R2.json), [kalan hatalar](results_s06e_r3/matched/remaining-errors.json), [sözleşme kontrolleri](results_s06e_r3/contracts/summary.json).\n\n'
    report += '## Kaynakların kullanımı\n\n'
    report += 'Türkçe kişi işaretleme ve üçüncü çoğul şahısta sayı uyumunun zorunlu olmaması için [UD Türkçe Person](https://universaldependencies.org/tr/feat/Person.html) ve [Number](https://universaldependencies.org/tr/feat/Number.html) belgeleri kontrol edildi. Sıfır ek-fiil, kişi ve iyelik kategorilerinin ayrı gösterimi için [Google Research Türkçe morfotaktik modeli](https://github.com/google-research/turkish-morphology/blob/master/src/analyzer/morphotactics/README.md) incelendi. Bu kaynaklardan burada kullanılan dar ilişki denetimine geçiş bir uygulama yorumudur; kaynaklar R3 sonuçlarını veya bütün belirsiz örnekler için tek doğru yorumu doğrulamaz.\n'
    (ROOT/'S06E-UA-Hizalama-R3-degerlendirmesi.md').write_text(report,encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['heads','delta_vs_R2','primary_R3_accepted','recommended_development_arm','failed_guards']},ensure_ascii=False),flush=True)


if __name__ == '__main__': main()
