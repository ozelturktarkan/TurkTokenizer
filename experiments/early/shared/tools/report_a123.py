"""Reconcile completed fixed experiments, routing, paired changes and a Turkish report."""
import collections
import copy
import gzip
import json
import random
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import bootstrap
from common import sha,save_json,lower,canonical_pos
from s06e_a123 import read,verified_selection,apply_a2
from s06e_a123bpe import Tokenizer as Codec
from s06e_r5bpe import Tokenizer as R5Codec
from a123_measurement import a2_summary,a2_accept


def rows(path):
    with gzip.open(path,'rt',encoding='utf-8') as src:return [json.loads(l) for l in src]


def comparison(before,after):
    assert len(before)==len(after);groups=collections.defaultdict(lambda:[0,0]);fixed=[];lost=[]
    for a,b in zip(before,after,strict=True):
        assert (a['id'],a['start'],a['end'])==(b['id'],b['start'],b['end'])
        assert a['candidate_lemma_pos']==b['candidate_lemma_pos']
        delta=int(b['preferred_lemma_pos'])-int(a['preferred_lemma_pos'])
        groups[b['document_id']][0]+=delta;groups[b['document_id']][1]+=1
        if delta==1:fixed.append(b)
        if delta==-1:lost.append(b)
    rng=random.Random(1230926);values=list(groups.values());samples=[]
    for _ in range(2000):
        draw=[rng.choice(values) for _ in values];samples.append(100*sum(r[0] for r in draw)/sum(r[1] for r in draw))
    samples.sort()
    return {'fixed':len(fixed),'regressed':len(lost),'net':len(fixed)-len(lost),
            'paired_document_bootstrap_95_delta_pp':[samples[49],samples[1949]],
            'document_groups':len(groups),'fixed_rows':fixed,'regressed_rows':lost}


def routing(condition,metrics,codec,config=None):
    source=ROOT/'results_a123/eval'/condition/'test/outputs.jsonl.gz';byid=collections.defaultdict(list)
    for row in metrics:byid[row['id']].append(row)
    c=collections.Counter();details=[]
    with gzip.open(source,'rt',encoding='utf-8') as src:
        for line in src:
            record=json.loads(line);out=record['output']
            if config is not None:apply_a2(out,config)
            encoded=codec.encode_from_analysis(out);assert codec.decode(encoded['input_ids'])==out['raw']
            c['roundtrip_sentences']+=1;c['input_bytes']+=len(out['raw'].encode('utf-8'));c['output_ids']+=len(encoded['input_ids'])
            spans={(s['start'],s['end']):s for s in encoded['spans'] if s['token_index'] is not None}
            for s in encoded['spans']:
                if s['route']=='BPE':c['BPE_bytes']+=len(out['raw'][s['start']:s['end']].encode('utf-8'));c['BPE_ids']+=len(s['input_ids'])
            for row in byid[record['id']]:
                c['words']+=1
                if not row['aligned']:c['unaligned']+=1;continue
                c['aligned']+=1;s=spans[(row['start'],row['end'])]
                if s['route']=='MORPH':
                    c['morph_words']+=1;c['morph_lemma_correct']+=row['preferred_lemma_pos'];c['morph_feature_correct']+=row['preferred_declared_features']
                else:c['BPE_words']+=1;c['reason:'+s['reason']]+=1
                details.append({'id':row['id'],'surface':row['surface'],'route':s['route'],'reason':s['reason'],
                                'lemma_correct':row['preferred_lemma_pos'],'feature_correct':row['preferred_declared_features']})
    result=dict(c)
    result.update(fallback_pct_aligned=100*c['BPE_words']/c['aligned'],
                  morphology_coverage_pct_all_words=100*c['morph_words']/c['words'],
                  morph_lemma_precision_pct=100*c['morph_lemma_correct']/c['morph_words'] if c['morph_words'] else None,
                  morph_feature_precision_pct=100*c['morph_feature_correct']/c['morph_words'] if c['morph_words'] else None,
                  BPE_bytes_pct=100*c['BPE_bytes']/c['input_bytes'],BPE_output_IDs_pct=100*c['BPE_ids']/c['output_ids'],
                  full_morpheme_path_accuracy_measured=False,A2_config=config)
    return result,details


def gap_audit(condition,metrics):
    index=collections.defaultdict(list);counts=collections.Counter();examples=collections.defaultdict(list)
    for row in metrics:index[row['id']].append(row)
    with gzip.open(ROOT/'results_a123/eval'/condition/'test/outputs.jsonl.gz','rt',encoding='utf-8') as src:
        for line in src:
            r=json.loads(line);out=r['output'];spans={(t['start'],t['end']):t for t in out['tokens']}
            for m in index[r['id']]:
                if m['preferred_lemma_pos']:continue
                t=spans.get((m['start'],m['end']));g=m['gold'];aa=t['analysis']['analyses'] if t else []
                reason=('RAW_SPAN_MISMATCH' if t is None else 'UNRESOLVED_SOURCE_MWT' if g is None else
                        'LEMMA_NOT_IN_CANDIDATES_OR_ROOT_LEXEME_REPRESENTATION_MISMATCH' if not any(lower(a['lemma'])==lower(g['lemma']) for a in aa) else
                        'POS_OR_DERIVATION_REPRESENTATION_MISMATCH' if not m['candidate_lemma_pos'] else 'RANKING_WITH_CORRECT_CANDIDATE')
                counts[reason]+=1
                if len(examples[reason])<15:examples[reason].append(m)
    assert sum(counts.values())==sum(not r['preferred_lemma_pos'] for r in metrics)
    return {'counts':dict(counts),'examples':dict(examples),'semantic_root_causes_not_human_adjudicated':True}


def table(headers,data):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+
                     ['| '+' | '.join(map(str,row))+' |' for row in data])


def main():
    dest=ROOT/'results_a123/comparison.json'
    if dest.exists():raise RuntimeError('Final report exists')
    seal=verified_selection();conditions=seal['test_conditions'];selected=seal['selected_condition']
    evaluation={c:{s:read(ROOT/'results_a123/eval'/c/s/'summary.json') for s in ('dev','test')} for c in conditions}
    metrics={c:rows(ROOT/'results_a123/eval'/c/'test/word-metrics.jsonl.gz') for c in conditions}
    paired={c:comparison(metrics['r5'],metrics[c]) for c in conditions if c!='r5'}
    a1=read(ROOT/'results_a123/A1-selection.json');a2=read(ROOT/'results_a123/A2-selection.json')
    a3=read(ROOT/'results_a123/A3-selection.json');fit={a:read(ROOT/'results_a123/fit'/a/'summary.json') for a in ('small','large')}
    contracts=read(ROOT/'results_a123/contracts.json');old_contracts=read(ROOT/'results_s06e_r5/contracts.json')
    calibrows=rows(ROOT/'results_a123/eval'/selected/'calib/word-metrics.jsonl.gz')
    best_diagnostic=max((r for r in a2['grid'] if r['accepted']),key=lambda r:r['feature_precision_pct'])
    bad=[r for r in calibrows if a2_accept(r,best_diagnostic['thresholds']) and not r['preferred_lemma_pos']]
    calibration_diagnosis={'scope':'POSTHOC_CALIB_DIAGNOSTIC_NOT_AN_ADDITIONAL_SELECTED_THRESHOLD',
        'highest_feature_precision_grid_cell':best_diagnostic,'wrong_lemma':len(bad),
        'wrong_without_source_projection':sum(not r['gold_projectable'] for r in bad),
        'wrong_with_projectable_gold_but_no_compatible_candidate':sum(r['gold_projectable'] and not r['candidate_lemma_pos'] for r in bad),
        'wrong_single_lemma_group':sum(r['lemma_single_group'] for r in bad)}
    save_json(ROOT/'results_a123/calibration-diagnosis.json',calibration_diagnosis)
    history={}
    for c in conditions[1:]:
        folder=ROOT/'results_a123/history'/c
        if folder.exists():history[c]={p.name:read(p/'summary.json')['counts'] for p in folder.iterdir() if (p/'summary.json').exists()}
    baseline=R5Codec();base_route,base_rows=routing('r5',metrics['r5'],baseline);del baseline
    config=seal['selected_config'];codec=Codec(config['arm'],config['weights'])
    native_route,native_rows=routing(selected,metrics[selected],codec)
    calibrated_route,calibrated_rows=(routing(selected,metrics[selected],codec,a2['config']) if a2['config'] else (None,[]))
    a2test=a2_summary(metrics[selected],a2['config']) if a2['config'] else None
    routing_results={'r5':base_route,'selected_before_A2':native_route,'selected_A2':calibrated_route}
    for name,rr in [('r5',base_rows),('selected',native_rows),('A2',calibrated_rows)]:
        with gzip.open(ROOT/'results_a123'/('test-routing-'+name+'.jsonl.gz'),'wt',encoding='utf-8',compresslevel=6) as sink:
            for r in rr:sink.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
    missing=gap_audit(selected,metrics[selected]);save_json(ROOT/'results_a123/TEST-remaining-errors.json',missing)
    save_json(ROOT/'results_a123/paired-TEST-changes.json',paired)
    counts=evaluation[selected]['test']['counts'];chosen_route=calibrated_route or native_route
    result={'status':'COMPLETE','selected_before_TEST':selected,
            'test':{c:evaluation[c]['test']['counts'] for c in conditions},'dev':{c:evaluation[c]['dev']['counts'] for c in conditions},
            'paired_TEST':{c:{k:v for k,v in p.items() if not k.endswith('_rows')} for c,p in paired.items()},
            'A1':a1,'A3':a3,'A2_status':a2['status'],'A2_CALIB':a2['selected_metrics'],'A2_TEST':a2test,
            'calibration_diagnosis':calibration_diagnosis,
            'routing_TEST':routing_results,'history':history,'fits_converged':{a:fit[a]['optimizer_success'] for a in fit},
            'diagnostics':contracts['diagnostics'],
            'candidate_ceiling_TEST_pct':100*counts['candidate_lemma_pos']/counts['words'],
            'rule_92_plus_BPE_8_target_met':bool(counts['preferred_lemma_pos_pct_all_words']>=92 and
                                               chosen_route['morph_lemma_precision_pct']>=92 and chosen_route['fallback_pct_aligned']<=8),
            'default_promoted':False,'full_morpheme_path_accuracy_measured':False,
            'source_provenance':read(ROOT/'data/a1a2a3-sources-v1/manifest.json')}
    save_json(dest,result)
    names={'r5':'R5 başlangıç','a1-small':'A1 küçük havuz','a1-large':'A1 büyük havuz','a3-control':'A3 genel tekrar kontrolü','a3-hn':'A3 genel tekrar + 252 MAIN'}
    report=['# S06E A1–A2–A3 büyük havuz deneyi', '',
        f"DEV seçimiyle dondurulan sürüm **{names[selected]}**. Yeni TEST kök+tür doğruluğu **{counts['preferred_lemma_pos']} / {counts['words']} = %{counts['preferred_lemma_pos_pct_all_words']:.4f}**. Eski varsayılan sürüm değiştirilmedi.", '',
        f"R5’e karşı yeni TEST’te net fark **{paired[selected]['net']:+d} doğru seçim**: {paired[selected]['fixed']} hata düzelirken {paired[selected]['regressed']} yeni hata oluştu. Belge gruplarıyla eşli bootstrap %95 fark aralığı [{paired[selected]['paired_document_bootstrap_95_delta_pp'][0]:.3f}, {paired[selected]['paired_document_bootstrap_95_delta_pp'][1]:.3f}] yüzde puan. Bu koşu yeni TEST’te genel kök+tür doğruluk artışı göstermedi.", '',
        '## Veri ve ölçüm', '',
        'Küçük TRAIN: 3.260 cümle / 28.248 sözcük kullanımı. Büyük TRAIN: 10.490 cümle / 103.709 sözcük kullanımı (IMST + BOUN). Yeni DEV: 293 cümle / 4.070 sözcük; CALIB: 382 / 2.266; TEST: 431 / 4.253. Bunlar bağlamlı kullanımlardır, benzersiz sözlük maddeleri değildir.', '',
        'Büyük havuzda kaynak etiketiyle uyumlu R5 adayı bulunan 81.973 kullanım var; bunların 55.129’unda uyumlu ve uyumsuz adaylar birlikte bulunduğu için yerel sıralayıcıya eğitim verildi. Küçük havuzda bu iki sayı 23.873 ve 16.402. Kaynak etiketiyle eşleşen aday bulunamayan kullanımlara yapay doğru analiz atanmadı.', '',
        'BOUN yalnız eğitimde kullanıldı. Yeni IMST bölümleri kaynak belge gruplarıyla ayrıldı; eski maruz kalınan cümleler ve saptanan yakın kopyalar dışlandı. BOUN’da kaynak belge kimliği bulunmadığından iki derlem arasında eksiksiz belge bağımsızlığı kanıtlanmış değildir. Eğitim havuzu insan tarafından bu projeye özel baştan sona doğrulanmış yeni bir altın veri seti değildir.', '',
        'Yalnız açık iki parçalı ad+ek-fiil kaynak birleşimleri yansıtıldı. Diğer çoklu sözcük birimleri çözümsüz tutuldu. Yukarıdaki tüm-sözcük paydası bunları ve ham konum eşleşmesi bulunamayanları içerir. UD kök/lexeme ve türetim temsilleriyle motorun temsili arasındaki farklar da hataya girer. Bu ölçüm eski 10.023 havuzunun karışık etiket ölçütüyle bire bir aynı değildir. Tam morfem yolu doğruluğu ölçülmüş sayılmaz.', '',
        'Özellik ölçütü mevcut denetlenebilir şemadır: VerbForm, Polarity, Voice ve iyelik kişi/sayı; uygun sözcük türlerinde Case, Number ve Person; açık ek-fiil birleşiminde COP yolu varlığı. Kaynaktaki bütün UD özelliklerini (örneğin her Aspect/Tense/Mood ayrımını) eksiksiz değerlendirdiği iddia edilmez.', '',
        '## A1 ve A3 karşılaştırması', '',
        table(['Koşul','DEV kök+tür','TEST kök+tür','TEST beyanlı özellik','TEST kesin karar','TEST yanlış kesin kök+tür'],[
            [names[c],f"{evaluation[c]['dev']['counts']['preferred_lemma_pos']}/4070",f"{evaluation[c]['test']['counts']['preferred_lemma_pos']}/4253 (%{evaluation[c]['test']['counts']['preferred_lemma_pos_pct_all_words']:.2f})",
             evaluation[c]['test']['counts']['preferred_declared_features'],evaluation[c]['test']['counts']['legacy_selected'],evaluation[c]['test']['counts']['legacy_selected_lemma_wrong']] for c in conditions]), '',
        'A3 kontrolü TEST’te R5’ten yalnız 2 kök+tür seçimi ileride. Yanlış kesin kararları 144 azaltırken 600 ek sözcükte kesin karardan kaçınıyor; kesin doğru kararlar da 3.236’dan 2.780’e düşüyor. Bu nedenle yanlış kesin karar sayısının düşmesi tek başına daha iyi genel doğruluk veya %92/%8 başarısı değildir.', '',
        'A1’de UA özellikleri ve önceden belirlenen L2/optimizasyon koşulları aynı tutuldu. AB04 sayımları ve hizalı n-gramlar da her kolun kendi eğitim verisinden üretildi. Dolayısıyla A1 küçük/büyük farkı toplam veri ve derlem bileşimi etkisidir; yalnız UA verisinin etkisini ayrı göstermez. İki koşu da 200 iterasyon sınırında durdu; optimizasyon tam yakınsama bildirmedi.', '',
        'A3: eğitimden hash sırasıyla seçilmiş 512 farklı cümlede birer kök+tür hedefi; deney kolunda bunlara 252 MAIN hedefi eklendi. İki turda doğru ve yanlış yapılandırmalar yeniden çıkarıldı, beş puan bileşeni için sıralama kaybı optimize edildi. Geçitler ve planlar her turda yeniden hesaplandı. Öğrenme, geçit ve plan seçimi üzerinden tam türev alan bir yöntem değildir; tur içinde sabitlenmiş bileşenlerle karesel menteşe kaybı kullanır. MAIN etiketleri tam ek yolu etiketi olarak kullanılmadı.', '',
        table(['Ağırlık','A3 kontrol','A3 + MAIN'],[[ch,f"{read(ROOT/'models/a123/a3-control.json')['weights'][i]:.5f}",f"{read(ROOT/'models/a123/a3-hn.json')['weights'][i]:.5f}"] for i,ch in enumerate(('UA','AB04 sözcük','AB04 ek yolu','POS n-gram','Morfoloji n-gram'))]), '',
        'Model seçimi yalnız DEV’de, A2 eşikleri yalnız CALIB’de yapıldı. TEST açılmadan önce kod, ağırlık ve kararlar hash ile donduruldu; TEST sonucuna göre yeniden model seçilmedi.', '']
    if history:
        report += ['## Eski havuz: toparlanma ve gerileme', '',
            table(['Koşul','MAIN doğru / 3000','R5’e göre düzelen','Yeni hata','252 hedefte toparlanan'],
                  [[names[c],p['main']['preferred_lemma_pos'],p['main']['fixed_vs_R5'],p['main']['regressed_vs_R5'],p['main']['MAIN_252_recovered']] for c,p in history.items() if 'main' in p]), '',
            'MAIN artık hard-negative kolu için eğitime maruz kalmış toparlanma ölçümüdür; bağımsız genelleme başarısı değildir. Eski kontroller de gözlenmiş gerileme kontrolleridir.', '']
        full=[(c,p) for c,p in history.items() if set(p)=={'main','calib','check','reserve'}]
        if full:
            report += [table(['Koşul','MAIN','Eski CALIB','CHECK','Reserve','Toplam kök+tür'],
                [['R5',2660,2097,1942,922,'7621/10023 (%76.04)']]+[
                    [names[c],p['main']['preferred_lemma_pos'],p['calib']['preferred_lemma_pos'],p['check']['preferred_lemma_pos'],
                     p['reserve']['preferred_lemma_pos'],str(sum(v['preferred_lemma_pos'] for v in p.values()))+'/10023'+
                     f" (%{100*sum(v['preferred_lemma_pos'] for v in p.values())/10023:.2f})"] for c,p in full]),'']
    report += ['## Kişi uyumu ve sözcük içi sınırlar','',
        table(['Koşul','Kişi uyumu / 19','Tam sınır eşleşmesi / 14','Beklenen ekleri içerme / 14'],
              [['R5',old_contracts['agreement']['preferred_correct'],old_contracts['segmentation']['preferred']['exact'],old_contracts['segmentation']['path_matches']]]+
              [[names[c],v['agreement']['preferred_correct'],v['segmentation']['exact'],v['segmentation_path_matches']] for c,v in contracts['diagnostics'].items()]),'',
        'Bu küçük kümeler önceden gözlenmiş yazılmış karşıt örneklerdir; genel doğruluk yüzdesi veya bağımsız TEST yerine geçmez. Kök+tür artarken bu ölçütlerde gerileme varsa ayrı bir açık olarak kalır.','']
    report += ['## A2 ve BPE', '',f"A2 CALIB durumu: **{a2['status']}**.", '']
    if a2test:
        report += [f"Seçilen eşikler: kök+tür {a2['config']['lemma_threshold']}, özellik {a2['config']['feature_threshold']}. TEST’te marj kapısından geçen {a2test['accepted']} sözcükte kök+tür kesinliği %{a2test['lemma_precision_pct']:.2f}, beyanlı özellik kesinliği %{a2test['feature_precision_pct']:.2f}. Tam ek yolunun kalibre edildiği anlamına gelmez.", '']
    else:
        report += ['Önceden belirlenen eşik ızgarasında iki kesinlik hedefini birlikte sağlayan, boş olmayan hücre bulunamadı. Sırf %92 görünmesi için bir yönlendirme kotası konmadı; eski marj kapısı tanı amacıyla korundu.', '']
        report += [f"Izgaradaki en yüksek özellik kesinliği %{best_diagnostic['feature_precision_pct']:.2f}; bu hücre yalnız {best_diagnostic['accepted']} / 2266 sözcüğü geçiriyor. Kalan {len(bad)} yanlış kök+tür kararı içinde {calibration_diagnosis['wrong_without_source_projection']} kaynak birimi yansıtılamıyor; {calibration_diagnosis['wrong_with_projectable_gold_but_no_compatible_candidate']} kayıtta yansıtılabilen etikete uyumlu aday yok. {calibration_diagnosis['wrong_single_lemma_group']} yanlış kararda tek kök+tür grubu var. Tek adayın marjının yüksek/alternatifsiz olması, doğru olduğu anlamına gelmiyor.",'']
    report += [table(['Yönlendirme','Morfoloji sözcükleri','Morfoloji kök+tür kesinliği','BPE / hizalı sözcük'],
        [[label,v['morph_words'],f"%{v['morph_lemma_precision_pct']:.2f}" if v['morph_lemma_precision_pct'] is not None else '—',f"%{v['fallback_pct_aligned']:.2f}"]
         for label,v in [('R5',base_route),('Seçilen, A2 öncesi',native_route),('Seçilen + A2',calibrated_route)] if v]), '',
        'BPE sözlüğü ve 224.309 token ID’si R5 ile bire bir aynı. Yeni kök/ek ID’si oluşturulmadı. UTF-8 bayt dönüşü, kod/URL koruması ve ham metnin kayıpsız geri kurulması kontrol edildi. Kayıpsızlık anlamsal doğruluk değildir.', '',
        '## Kalan açıklar', '',
        f"Yeni TEST’te mevcut aday havuzunun bu kaynak eşleme ölçütüne göre tavanı %{result['candidate_ceiling_TEST_pct']:.2f}. %92 morfolojik motor + en fazla %8 BPE hedefi bu koşuda {'sağlandı' if result['rule_92_plus_BPE_8_target_met'] else '**sağlanmadı**'}.", '',
        table(['Hata grubu','Adet'],list(missing['counts'].items())), '',
        'Bir sonraki geliştirmede kaynak kök/lexeme ve türetim eşlemeleri insan denetimiyle ayrılmalı; gerçek sözlük/gramer eksikleri bundan sonra düzeltilmeli. Yalnız bu rapordaki TEST hatalarına ayarlama yapılacaksa bu TEST de geliştirme verisi olarak yeniden etiketlenmeli ve yeni bir değerlendirme kümesi ayrılmalıdır.', '',
        '## Kullanım', '',
        '```python','from s06e_a123bpe import load_selected','tokenizer = load_selected()','encoded = tokenizer.encode("Benim çocuğum kitabı okuyor.")','assert tokenizer.decode(encoded) == "Benim çocuğum kitabı okuyor."','```', '',
        'Yerel Python ile çalıştırılabilir. Seçim, TEST’ten önceki mühürden yüklenir; model ve kod hash’leri doğrulanır.', '',
        'Kaynaklar: [UD Turkish BOUN](https://github.com/UniversalDependencies/UD_Turkish-BOUN), [UD Turkish IMST](https://github.com/UniversalDependencies/UD_Turkish-IMST). Kullanılan commit, lisans, indirme ve SHA-256 kayıtları `data/a1a2a3-sources-v1/manifest.json` içindedir.', '']
    (ROOT/'S06E-A123-degerlendirmesi.md').write_text('\n'.join(report),encoding='utf-8')
    verified_selection()
    print(json.dumps({'selected':selected,'TEST':counts,'routing':routing_results,'target_met':result['rule_92_plus_BPE_8_target_met']},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
