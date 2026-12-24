"""Build the 32 display-only inputs from the four immutable P136 records."""
from itertools import product
from common import BASE, OLD, PLAN, MODEL, read, rows, jsonl, save, sha, sources, verify_external
from shape import make_batch, shape_identity
from readout import EXPECTED, validate_readout

VIEWS = ('SF', 'P0G0')
LAYOUTS = ('P10', 'R2')
CELLS = tuple(''.join(x) for x in product('RT', repeat=3))
CONTROLS = ('RRR', 'TTT')
SOURCE_IDS = {
    ('R','P10'): 'perm:resim:SVO:P10', ('R','R2'): 'diag:C01:SVO:subject:R2',
    ('T','P10'): 'perm:tahta:SVO:P10', ('T','R2'): 'diag:C03:SVO:subject:R2',
}
CHOICES = {'P10': ['yazar','Belirtilmedi','ressam','memur'], 'R2': ['memur','Belirtilmedi','ressam','yazar']}
MARKERS = {'question':'Soru: ', **{c:c+') ' for c in 'ABCD'}, 'answer':'Cevap:'}
PREFIXES = ('[C3] ', 'C3 | ', 'Soru: ')

def token_layout(prompt, encoding):
    markers = {}
    for name, marker in MARKERS.items():
        assert prompt.count('\n' + marker) == 1
        offset = prompt.index('\n' + marker) + 1
        markers[name] = next(i for i,(start,end) in enumerate(encoding.offsets) if start <= offset < end)
    return dict(active=len(encoding.ids), last_active=len(encoding.ids)-1, markers=markers)

def factor_lines(lines):
    indexes = []
    for prefix in PREFIXES:
        index, = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        indexes.append(index)
    return indexes

def render(source_r, source_t, cell):
    base = source_r.split('\n')
    donor = source_t.split('\n')
    indexes = factor_lines(base)
    assert len(base) == len(donor)
    assert [i for i,(a,b) in enumerate(zip(base,donor)) if a!=b] == indexes
    # The only differing component of the middle line is the object field.
    r_parts, t_parts = base[indexes[1]].split(' | '), donor[indexes[1]].split(' | ')
    obj, = [i for i,p in enumerate(r_parts) if p.startswith('nesne=')]
    assert len(r_parts)==len(t_parts) and [i for i,p in enumerate(r_parts) if p!=t_parts[i]]==[obj]
    for k,idx in enumerate(indexes):
        if cell[k]=='T':
            if k==1:
                r_parts[obj]=t_parts[obj]
                base[idx]=' | '.join(r_parts)
            else:
                base[idx]=donor[idx]
    return '\n'.join(base)

def make_dataset():
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(MODEL/'tokenizer.json'))
    assert [tok.encode(' '+c,add_special_tokens=False).ids for c in 'ABCD']==[[x] for x in EXPECTED]
    inputs={r['id']:r for r in rows(OLD/'data/inputs/main.jsonl') if r['id'] in SOURCE_IDS.values()}
    pred={(r['id'],r['arm']):r for r in rows(OLD/'results/predictions.jsonl') if r['phase']=='main' and r['id'] in SOURCE_IDS.values()}
    public={r['id']:r for r in rows(OLD/'data/public/main.jsonl') if r['id'] in SOURCE_IDS.values()}
    plan=read(PLAN/'PLAN-KONTROL.json')
    endpoints={(a['id'],a['view']):a for a in plan['archived_endpoints']}
    assert tuple(plan['cells'])==CELLS and len(pred)==len(endpoints)==8
    data=[]; archive={}
    for cell in (*CONTROLS, *(c for c in CELLS if c not in CONTROLS)):
        for layout in LAYOUTS:
            r_id,t_id=SOURCE_IDS['R',layout],SOURCE_IDS['T',layout]
            for arm in VIEWS:
                for rid in (r_id,t_id):
                    x=inputs[rid]
                    assert x['routing']['selected_event_id']=='C3' and x['computed_field']['value'].lower()=='ressam'
                    assert public[rid]['choices']==CHOICES[layout] and x['query']['requested_role']=='SUBJECT'
                prompt=render(inputs[r_id]['prompts'][arm],inputs[t_id]['prompts'][arm],cell)
                enc=tok.encode(prompt,add_special_tokens=False)
                geometry=shape_identity(make_batch(enc.ids))
                key=f'{cell}:{layout}:{arm}'
                row=dict(id=key,cell=cell,layout=layout,arm=arm,phase='archive' if cell in CONTROLS else 'hybrid',
                         choices=CHOICES[layout],prompt=prompt,token_ids=enc.ids,token_layout=token_layout(prompt,enc),
                         prompt_sha256=__import__('hashlib').sha256(prompt.encode()).hexdigest(),shape=geometry,
                         source_by_factor={name:SOURCE_IDS[cell[i],layout] for i,name in enumerate(('event','evidence','question'))})
                if cell in CONTROLS:
                    source=SOURCE_IDS[cell[0],layout]
                    old=inputs[source]; prior=pred[source,arm]; anchor=endpoints[source,arm]
                    assert prompt==old['prompts'][arm] and enc.ids==old['ids'][arm] and row['token_layout']==old['layout'][arm]
                    assert geometry==prior['shape'] and prior['logits']==anchor['logits']
                    assert prior['top_logit_ties']==anchor['ties'] and CHOICES[layout][prior['prediction']]==anchor['winner']
                    archive[key]={'source_id':source, **{k:prior[k] for k in ('logits','probabilities','prediction','top_logit_ties','shape')}}
                data.append(row)
    return data,archive

def prepare():
    verify_external()
    assert not (BASE/'controls/ready.json').exists() and not any((BASE/'results').iterdir())
    data,archive=make_dataset()
    jsonl(BASE/'data/inputs.jsonl',data)
    save(BASE/'data/archive.json',archive)
    validate_readout(EXPECTED)
    save(BASE/'data/manifest.json',dict(rows=len(data),archive=8,hybrid=24,label_token_ids=EXPECTED,
         files_sha256={n:sha(BASE/'data'/n) for n in ('inputs.jsonl','archive.json')},sources=sources()))
