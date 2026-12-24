"""Sparse real rescoring and unchanged-decision proofs for the P168 veto."""
from collections import Counter
from a23.model_p168 import ranker,vectors
from experiments.p167_scoped_a2.provenance import clean
from experiments.p166_pair_local.rules import possibly_active,apply
from experiments.p148_selector.run import equivalent


def predict(rows,scorer,proofs,provider,codec,forced,tick,label):
    from context_p21 import prepare_text
    from boundary_p21 import boundaries
    from candidates_p21 import encodable
    chooser=ranker(scorer,proofs)
    output,ledger,plans=[],[],{}
    counts=Counter(units=len(rows))
    for i,row in enumerate(rows):
        identity=(row['id'],row['unit']);decision=row['decision'];changed=False;guard=None
        if possibly_active(decision) or identity in forced:
            if row['text'] not in plans:
                plan=prepare_text(row['text']);plans[row['text']]=plan,boundaries(plan)
            plan,boundary=plans[row['text']];unit=plan.units[row['unit']]
            assert (unit.start,unit.end,plan.text[unit.start:unit.end])==(row['start'],row['end'],row['raw'])
            assert boundary[row['unit']]==row['boundary']
            native=provider.candidates(row['raw'])
            keys={p['key'] for p in native['paths']}
            assert native['search_complete']==row['search_complete']
            assert bool(row['gold_key'] and row['gold_key'] in keys)==row['reachable']
            new=chooser.choose(plan.words(unit),unit.index,native['paths'],codec)
            assert equivalent(chooser.last_old,decision),('P168_BASELINE_DRIFT',identity)
            guard=chooser.last_guard
            if chooser.trace:
                keys,before,after=chooser.trace
                changed=vectors(before)!=vectors(after)
                legacy,legacy_active=apply(keys,before.total,before.local,before.context)
                assert not guard or (legacy_active and not changed)
                assert guard or tuple(getattr(after,k) for k in ('total','local','context'))==legacy
                ledger.append({'id':row['id'],'unit':row['unit'],'raw':row['raw'],'text':row['text'],
                    'keys':keys,'P21':vectors(before),'P168':vectors(after),
                    'legacy_override_eligible':legacy_active,'guard_evidence':guard,
                    'score_changed':changed,'forced_control':identity in forced})
            counts['rescored']+=1;counts['guarded']+=bool(guard);counts['score_changed']+=changed
            if counts['rescored']<=8:tick(label+'_initial_rescore',done=counts['rescored'])
        else:
            safety=(row['boundary'],row['search_complete'],row['encodable'])
            new=proofs.inactive_cache(row['raw'],decision,decision,safety,safety)
            counts['cached_inactive']+=1
        if not changed:
            assert equivalent(clean(new),decision)
        new_row={**row,'decision':new,
            'correct':bool(row['gold_key'] and new and new['path']['key']==row['gold_key']),
            'encodable':bool(new and encodable(new['path'],codec)),
            'p166_score_changed':changed, # Existing comparison helper's A3-vs-P21 field.
            'p168_score_changed':changed,'p168_guarded':bool(guard)}
        output.append(new_row)
        if (i+1)%4096==0 or i+1==len(rows):tick(label,done=i+1,total=len(rows),**dict(counts))
    return output,ledger,dict(counts)
