"""Known-answer checks for paired effects and cluster interval direction."""
from common import *
from report import comparison

def check():
    wanted={}; seeds=config()['seeds']
    for split in ('lexical','order','composition'):
        for g in range(2):
            for role in ('subject','object','owner'):
                ident=f'{split}:{g}:{role}'
                wanted[ident]=dict(id=ident,group=f'{split}:{g}',split=split,role=role)
    receipts={}
    for name,signs in [('positive',[1,1,1]),('negative',[-1,-1,-1]),('zero',[0,0,0]),('opposed_seeds',[1,0,-1])]:
        runs={}
        for seed,sign in zip(seeds,signs):
            runs[('graph',seed)]={i:{'correct':sign>0} for i in wanted}
            runs[('plain',seed)]={i:{'correct':sign<0} for i in wanted}
        r=comparison(runs,wanted,'plain')
        expected=sum(signs)/len(signs)
        assert abs(r['delta']-expected)<1e-12
        assert all(abs(v-expected)<1e-12 for v in r['ci']), r
        assert r['positive_in_all_seeds']==all(v>0 for v in signs)
        assert r['positive_ci']==(expected>0)
        assert r['per_seed']==signs
        for seed,sign in zip(seeds,signs):
            f=r['fixed_and_broken_by_seed'][str(seed)]
            assert f['fixed']==(len(wanted) if sign>0 else 0)
            assert f['broken']==(len(wanted) if sign<0 else 0)
        receipts[name]=r
    save(BASE/'tests/report.json',dict(status='PASS',at=now(),known_answer_cases=receipts,
        synthetic_fixtures_only=True,real_eval_predictions_read=False))
    log('REPORT MATH PASS')

if __name__=='__main__':
    check()
