"""Independent structured score reconstruction and local linear ranking surrogate.

Reference gates, group shifts and plan proposals are frozen only inside each
mining round, then recomputed by the real decoder with the learned weights.
"""
from common import GlobalSelector
from analysis_schema_s06e import signature
from r5.sequence import BOS, EOS
import audit_s05_ua_scores as audit


def components(selector, out, block):
    ts = out['tokens']; base = GlobalSelector._unaries(selector, ts, block)
    events = {e['token']:e for e in out['ab04_view_evidence']['tokens']}; result = {}
    for i in block:
        raw, _ = selector.view_evidence.token(ts[i]); ev = events.get(i)
        effective = ev['effective_weight'] if ev else 0.; peak = max((v['J'] for v in raw.values()), default=0.)
        local = selector.ranker.token(ts, i); result[i] = {}
        for a in ts[i]['analysis']['analyses']:
            aid = a['analysis_id']; v = raw[aid]
            terms = {'fixed_rule_and_cost':base[i][aid], 'UA':local[aid],
                     'AB04_W':effective*.5*v['W'], 'AB04_P':effective*.5*v['P'],
                     'fixed_center':-effective*peak,
                     'R2_adjustment':ev.get('within_path_weighted_adjustments',{}).get(aid,0.) if ev else 0.}
            audit.close(sum(terms.values()), base[i][aid] + local[aid] + (effective*ev['scores'][aid] if ev else 0.))
            result[i][aid] = terms
    return result


def breakdown(selector, out, block, choice, values):
    score, path, config = choice[:3]
    result = {k:0. for k in ('fixed_rule_and_cost','UA','AB04_W','AB04_P','fixed_center','R2_adjustment','ngram_pos','ngram_morph','fixed_relations')}
    ts = out['tokens']; tags = [BOS,BOS]
    for i, aid in zip(block,path,strict=True):
        if not aid:
            tags.append(signature('X' if any(c.isalnum() for c in ts[i]['raw']) else 'PUNCT',{})); continue
        for k,v in values[i][aid].items(): result[k] += v
        a = next(a for a in ts[i]['analysis']['analyses'] if a['analysis_id'] == aid)
        tags.append(signature(a['output_pos'],a['features']))
    tags.append(EOS)
    for j in range(2,len(tags)):
        a,b,c = tags[j-2:j+1]
        result['ngram_pos'] += selector.ngram_weight*.6*selector.ngram.pos_scale*selector.ngram.logp('pos',a[0],b[0],c[0])
        result['ngram_morph'] += selector.ngram_weight*.4*selector.ngram.morph_scale*selector.ngram.logp('morph',a[1],b[1],c[1])
    result['fixed_relations'] = selector.relation_weight*sum(p['score'] for p in config['plans'])
    audit.close(result['fixed_relations'],config['score']); audit.close(sum(result.values()),score)
    return result


def contrast(rt, out, target, positive):
    s = rt.context_selector; token = out['tokens'][target]; allids = {a['analysis_id'] for a in token['analysis']['analyses']}
    assert positive and positive < allids
    sol = next(sol for sol in out['global_solutions'] if target in sol['indices']); block = sol['indices']
    captured = s.audit_captured[tuple(block)]; vals = components(s,out,block)
    for i in block:
        for aid,value in captured['unaries'][i].items(): audit.close(sum(vals[i][aid].values()),value)
    actual = audit.best(s,out,block,captured,vals)
    audit.close(actual[0],sol['score'])
    bindings = sol['analysis_bindings']; ids = tuple(bindings.get(i,bindings.get(str(i))) or '' for i in block)
    assert actual[1] == ids
    positive_choice = audit.best(s,out,block,captured,vals,target,positive)
    negative_choice = audit.best(s,out,block,captured,vals,target,allids-positive)
    if positive_choice is None or negative_choice is None:
        return {'status':'NO_POSITIVE_OR_NEGATIVE_WITHIN_RETAINED_CONFIGURATIONS'}
    p = breakdown(s,out,block,positive_choice,vals); n = breakdown(s,out,block,negative_choice,vals)
    delta = {k:p[k]-n[k] for k in p}; theta = rt.weights
    x = [delta['UA']/theta[0],delta['AB04_W']/theta[1],
         (delta['AB04_P']+delta['R2_adjustment'])/theta[2],delta['ngram_pos']/theta[3],delta['ngram_morph']/theta[4]]
    constant = delta['fixed_rule_and_cost']+delta['fixed_center']+delta['fixed_relations']
    gap = positive_choice[0]-negative_choice[0]
    audit.close(constant+sum(a*b for a,b in zip(x,theta)),gap)
    margin = s.s06e_marginals[target]
    audit.close(gap,max(margin[a] for a in positive)-max(margin[a] for a in allids-positive))
    return {'status':'OK','x':x,'constant':constant,'current_gap':gap,'components_delta':delta,
            'positive_analysis_id':positive_choice[1][block.index(target)],
            'negative_analysis_id':negative_choice[1][block.index(target)],
            'current_preferred_correct':ids[block.index(target)] in positive,
            'retained_configurations':len(captured['configs']),
            'positive_configuration':positive_choice[3],'negative_configuration':negative_choice[3],
            'score_reconstruction_verified':True,'marginal_gap_verified':True}
