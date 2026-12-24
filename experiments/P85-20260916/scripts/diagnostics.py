from common import *
import collections,unicodedata

def run():
 cache=prepared();train=read(P80/'data/task-train.json');evaluation=read(P80/'data/task-eval.json');docs=read(P82/'fixtures/corpus.json')
 norm=lambda s:' '.join(unicodedata.normalize('NFKC',s).casefold().split())
 overlap=set(norm(r['text']) for r in train)&set(norm(r['text']) for r in evaluation);movieover=set(r['movie'] for r in train)&set(r['movie'] for r in evaluation);assert not movieover and not overlap
 patterns={tuple(b[3]) for r in train for b in fuse(cache[r['id']]['space']) if b[0]==3}
 compounds={(b[1],tuple(b[3])) for r in train for b in fuse(cache[r['id']]['space']) if b[0]==3}
 hits=[b for r in evaluation for b in fuse(cache[r['id']]['space']) if b[0]==3]
 unseens=dict(fused_occurrences=len(hits),suffix_chain_unseen_occurrences=sum(tuple(b[3]) not in patterns for b in hits),root_suffix_combination_unseen_occurrences=sum((b[1],tuple(b[3])) not in compounds for b in hits),training_unique_suffix_chains=len(patterns),training_unique_root_suffix_combinations=len(compounds),note='These counts show compositional coverage, not separate rare-word accuracy. No per-combination embedding row is allocated.')
 ratios={}
 for name,rows in [('panel',[d for d in docs if d['id'] not in {r['id'] for r in train+evaluation}]),('evaluation',evaluation)]:
  values=[dict(id=r['id'],bpe=len(cache[r['id']]['bpe']),p84=len(cache[r['id']]['space']),p85=len(fuse(cache[r['id']]['space']))) for r in rows]
  ratios[name]=dict(minimum_p85_to_bpe=min(v['p85']/v['bpe'] for v in values),maximum_p85_to_bpe=max(v['p85']/v['bpe'] for v in values),maximum_p85_positions=max(v['p85'] for v in values),five_largest_savings=sorted(values,key=lambda v:v['bpe']-v['p85'],reverse=True)[:5])
 write(BASE/'results/diagnostics.json',dict(status='PASS',train_eval_normalized_exact_overlap=0,train_eval_movie_overlap=0,unseen_combinations=unseens,position_ratios=ratios,closed_test_used=False))
 print(json.dumps(unseens),flush=True)
if __name__=='__main__':run()