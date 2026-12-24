"""Calculate the planned finite differences from saved scores."""
from itertools import combinations, product
from statistics import mean
from common import BASE, read, rows, save, verify_ready
from prepare import CELLS, LAYOUTS, VIEWS, CHOICES

FACTORS=('olay','nesne_kanıtı','soru')

def analyze(predictions):
    cells={}
    assert len(predictions)==32
    for row in predictions:
        cell,arm,layout=row['cell'],row['arm'],row['layout']
        assert cell in CELLS and arm in VIEWS and layout in LAYOUTS and row['choices']==CHOICES[layout]
        by_layout=cells.setdefault((cell,arm),{})
        assert layout not in by_layout
        logits=row['logits'];ties=[i for i,v in enumerate(logits) if v==max(logits)]
        assert row['prediction']==ties[0] and row['top_logit_ties']==ties
        by_layout[layout]=dict(scores=dict(zip(row['choices'],logits)),artist=logits[2],absence=logits[1],
                               margin=logits[2]-logits[1],winner=row['choices'][ties[0]],letter='ABCD'[ties[0]],
                               ties=['ABCD'[i] for i in ties])
    swap={}
    for (cell,arm),scores in cells.items():
        bef,aft=scores['P10'],scores['R2']
        swap[cell,arm]=dict(before=bef,after=aft,artist_change=aft['artist']-bef['artist'],
                            absence_change=aft['absence']-bef['absence'],d=aft['margin']-bef['margin'],
                            answer_changed=aft['winner']!=bef['winner'])
    def effect(cell,arm):return swap[cell,arm]['d']
    singles=[];means=[]
    for i,name in enumerate(FACTORS):
        group=[]
        for cell in CELLS:
            if cell[i]=='T':continue
            other=cell[:i]+'T'+cell[i+1:]
            pair=dict(factor=name,from_cell=cell,to_cell=other,views={})
            for arm in VIEWS:
                a,b=swap[cell,arm],swap[other,arm]
                pair['views'][arm]=dict(p10=b['before']['margin']-a['before']['margin'],
                                        r2=b['after']['margin']-a['after']['margin'],effect=b['d']-a['d'])
            pair['P0G0_minus_SF']=pair['views']['P0G0']['effect']-pair['views']['SF']['effect']
            group.append(pair)
        singles.extend(group)
        means.append(dict(factor=name,**{arm:mean(p['views'][arm]['effect'] for p in group) for arm in VIEWS},
                          P0G0_minus_SF=mean(p['P0G0_minus_SF'] for p in group)))
    doubles=[];triples={}
    for arm in VIEWS:
        for i,j in combinations(range(3),2):
            k=3-i-j;at={}
            for background in 'RT':
                corners={}
                for a,b in product('RT',repeat=2):
                    code=list('RRR');code[i],code[j],code[k]=a,b,background
                    corners[a+b]=effect(''.join(code),arm)
                at[background]=corners['TT']-corners['RT']-corners['TR']+corners['RR']
            doubles.append(dict(view=arm,factors=[FACTORS[i],FACTORS[j]],background_factor=FACTORS[k],interaction=at))
            triple=at['T']-at['R']
            assert triples.setdefault(arm,triple)==triple
    return dict(cells=[dict(cell=c,view=v,**swap[c,v]) for c in CELLS for v in VIEWS],
                conditional_effects=singles,mean_effects=means,two_factor=doubles,three_factor=triples,
                endpoint_gap={arm:effect('TTT',arm)-effect('RRR',arm) for arm in VIEWS},
                note='Karma hücreler model tercihi tanısıdır. SF kanıt sözcüğü ve görünür nesne aralığı birlikte değişir.')

def write_report():
    verify_ready()
    out=BASE/'results'
    tech=read(out/'technical.json')
    assert tech['status']=='PASS' and tech['archive_passed']==8 and tech['calls']==32
    report=analyze(rows(out/'predictions.jsonl'))
    assert report['endpoint_gap']=={'SF':2.1875,'P0G0':15.375}
    save(out/'summary.json',report)
    lines=['P138 | 8 arşiv kontrolü ve 24 karma girdi tamamlandı.',
           'm = ressam − Belirtilmedi; d = m(R2) − m(P10). Kod sırası olay / kanıt / soru.',
           'Hücre  Görünüm  P10 marj  R2 marj  d  |  P10 cevabı → R2 cevabı']
    for row in report['cells']:
        before,after=row['before'],row['after']
        lines.append(f"{row['cell']}  {row['view']}  {before['margin']:+g}  {after['margin']:+g}  {row['d']:+g}  |  {before['winner']} → {after['winner']}")
    lines.append('\nTek konumu R → T değiştirmenin d üzerindeki etkisi: SF, P0G0, P0G0−SF')
    for row in report['conditional_effects']:
        lines.append(f"{row['factor']} {row['from_cell']}→{row['to_cell']}  {row['views']['SF']['effect']:+g}  {row['views']['P0G0']['effect']:+g}  {row['P0G0_minus_SF']:+g}")
    lines+=['\nDört arka planın eşit ağırlıklı ortalaması']+[f"{r['factor']}  SF {r['SF']:+g}  P0G0 {r['P0G0']:+g}" for r in report['mean_effects']]
    lines+=['\nİkili etkileşimler (arka plan R, T)']+[f"{r['view']} {' × '.join(r['factors'])}: {r['interaction']['R']:+g}, {r['interaction']['T']:+g}" for r in report['two_factor']]
    lines+=['Üçlü etkileşim: '+str(report['three_factor']),report['note'],'Ham skorlar, eşitlikler ve şık sırasına göre marjlar: summary.json']
    (out/'SONUC.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
