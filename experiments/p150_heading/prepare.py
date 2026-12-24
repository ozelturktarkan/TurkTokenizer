"""Version expectations separately; never infer a label from a selected path."""
import json
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.p150_heading.rules import key,tr_lower,structural_checks


def main():
    source=json.loads((ROOT/'experiments/p149_counterexamples/cases.json').read_text(encoding='utf8'))
    rows=[]
    roots={'kiliseleri':'kilise','çocukları':'çocuk','arkadaşları':'arkadaş'}
    for old in source:
        expected=[]
        for pattern in old['allowed']:
            if old['family']=='object':
                root=roots[tr_lower(old['target'])]
                ending='CASE_ACC' if 'CASE_ACC' in pattern['require'] else 'POSS_3_SING'
                expected.append(key(root,'NOUN',[['NUMBER_PL','-'],[ending,'-']]))
            else:expected.append(key(tr_lower(old['target']),pattern['pos']))
        rows.append({**old,'p149_partial_allowed':old['allowed'],'expected_keys':expected,
                     'expectation_version':'P150_AGENT_DRAFT_EXACT_PATHS_NOT_GOLD'})
    extras=[
        ('ÖZGÜR BUGÜN GELDİ.','ÖZGÜR','PROPN'),
        ('ÖZGÜR BİR KİTAP ALDI.','ÖZGÜR','PROPN'),
        ('GÜZEL BİR HABER ALDIK.','GÜZEL','ADJ'),
        ('ZORUNLU BİR KURAL.','ZORUNLU','ADJ'),
        ('Bugün ÖZGÜR geldi.','ÖZGÜR','PROPN'),
        ('"ZORUNLU BİR KURAL"','ZORUNLU','ADJ'),
        ('BU ZORUNLU BİR KURAL: Ayrıntısı aşağıda.','ZORUNLU','ADJ'),
        ('ANKARA BUGÜN SOĞUK.','ANKARA','PROPN'),
    ]
    for i,(text,target,pos) in enumerate(extras,1):
        rows.append({'id':f'p150-heading-{i:02d}','family':'caps','text':text,'target':target,
                     'expected_keys':[key(tr_lower(target),pos)],'kind':'clear',
                     'origin':'AGENT_AUTHORED_HEADING_CONTROL','eligible_as_training_label':False,
                     'expectation_version':'P150_AGENT_DRAFT_EXACT_PATHS_NOT_GOLD',
                     'reason':'Kişi/yer adı veya sıfat kullanımı için ajan yazımı kontrol; bağımsız insan etiketi değildir.'})
    assert len(rows)==36
    with (BASE/'cases.json').open('x',encoding='utf8') as f:json.dump(rows,f,ensure_ascii=False,indent=2)
    print('36 tam yol beklentisi hazirlandi; deney calistirilmadi.')


if __name__=='__main__':main()
