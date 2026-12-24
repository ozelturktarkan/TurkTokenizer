"""Fixed-checkpoint sensitivity only; masked modes have no A2 and cannot deploy."""
from collections import Counter
import torch
from experiments.p160_tiny_selector.model import collate
from experiments.p160_tiny_selector.policy import in_scope


@torch.no_grad()
def assess(heldout,probes,scorer,config,progress):
    arms = ('full','context_masked','chain_zero')
    summaries,details = {},{}
    for name,rows in [('heldout',heldout),('review_probes',probes)]:
        count = Counter(units=len(rows),in_scope=0,outside_scope=0,p21_correct=0)
        for arm in arms:
            count[arm+'_correct']=0
            count[arm+'_gains']=0
            count[arm+'_losses']=0
            count[arm+'_choices_different_from_full']=0
        records = []
        for i in range(0,len(rows),config['batch_size']):
            chunk = rows[i:i+config['batch_size']]
            active = [j for j,r in enumerate(chunk) if in_scope(r['words'],r['keys'],config,scorer.vocab)]
            scores = {arm:[r['base_total'] for r in chunk] for arm in arms}
            if active:
                batch = collate([chunk[j] for j in active],scorer.device,scorer.vocab)
                for arm in arms:
                    delta = scorer.model.residual(batch,arm).cpu().tolist()
                    for n,j in enumerate(active):
                        scores[arm][j] = [b+d for b,d in zip(chunk[j]['base_total'],delta[n])]
            for j,r in enumerate(chunk):
                pick = lambda values:r['keys'][max(range(len(r['keys'])),key=lambda k:(values[k],-k))]
                old = pick(r['base_total'])
                new = {arm:pick(scores[arm][j]) for arm in arms}
                count['in_scope' if j in active else 'outside_scope'] += 1
                count['p21_correct'] += old==r['gold_key']
                for arm in arms:
                    count[arm+'_correct'] += new[arm]==r['gold_key']
                    count[arm+'_gains'] += old!=r['gold_key'] and new[arm]==r['gold_key']
                    count[arm+'_losses'] += old==r['gold_key'] and new[arm]!=r['gold_key']
                    count[arm+'_choices_different_from_full'] += new[arm]!=new['full']
                records.append({'id':r['id'],'unit':r['unit'],'document':r['document'],'raw':r['raw'],
                    'gold_key':r['gold_key'],'old_key':old,'choices':new,'in_scope':j in active,
                    'review_classification':r.get('review_classification'),
                    'agent_review_only':r.get('agent_review_only',False),
                    'eligible_as_training_label':False})
            progress('diagnostic_'+name,done=min(i+len(chunk),len(rows)),total=len(rows))
        summaries[name] = dict(count)
        details[name] = records
    return {'scope':'REUSED_TRAIN_DOCUMENT_HELDOUT_DIAGNOSTIC_NOT_INDEPENDENT_TEST',
            'summary':summaries,'records':details,
            'interpretation':'Same checkpoint masking is sensitivity, not a separately trained ablation or a causal gain proof; no masked-mode A2.',
            'context_masked':'All non-target word vectors zeroed; target spelling, positions and sentence length remain.',
            'chain_zero':'Ordered event-chain vector zeroed; root/root POS/final POS remain.',
            'reference_warning':'Review probes can have suspect source references; their source agreement is NOT a verified accuracy claim.'}
