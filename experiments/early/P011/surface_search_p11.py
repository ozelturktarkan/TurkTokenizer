"""Native search with two explicit hooks: initial state and prefix viability.

The traversal, budgets, final candidate binding, costs, IDs and trace logic
are copied from the pinned native engine. New rules live in r2_analyzer.py.
"""
from r5.engine import Node, NOM, NOM_CONVERT, lower, pos_out, fingerprint, feat_tuple

class PathIdentitySearchMixin:
    def analyze(self,word):
        if word in self._cache:return self._cache[word]
        raw=word;normalized=lower(raw).replace('’',"'");apostrophe=normalized.find("'")
        target=normalized.replace("'",'')
        if normalized.count("'") > 1 or apostrophe == 0 or apostrophe == len(normalized)-1:
            return {'raw':raw,'normalized':normalized,'status':'RAW','analyses':[],
                    'search_complete':True,'reason':'MULTIPLE_APOSTROPHES'}
        if not target or not target.isalpha():
            return {'raw':raw,'normalized':normalized,'status':'RAW','analyses':[],'search_complete':True,'reason':'NON_ALPHABETIC_OR_SEPARATE_TOKEN'}
        found={};visited_nodes=0;budget=False
        seeds=self.lexicon.seeds(target)+[e for stem,entries in self.bound_seeds.items() if target.startswith(stem) for e in entries]
        for e in seeds:
            if not self._entry_allowed(e,raw,apostrophe):continue
            initial=self._initial(e)
            stack=[initial];seen=set()
            while stack:
                n=stack.pop();key=(n.surface,n.pos,n.phase,n.ids,n.feats,n.paradigm)
                if key in seen:continue
                seen.add(key);visited_nodes+=1
                if visited_nodes>self.max_nodes:budget=True;break
                if n.surface==target and self._final_ok(n):
                    f=dict(n.feats)
                    if n.pos in NOM and n.phase not in {'AGR'}:f.setdefault('Case','Nom');f.setdefault('Number',n.nominal_number)
                    if e.pos=='VERB' or n.pos=='VERB':f.setdefault('Polarity','Pos')
                    analysis={'lexeme_id':e.id,'lemma':e.lemma,'root_pos':e.pos,'output_pos':pos_out(n.pos),'record_ids':list(n.ids),
                              'morpheme_ids':list(n.mids),'features':f,'surface':target,'realization_trace':list(n.traces),
                              'registry_version':self.version,'source':'R5_REGISTRY_GRAPH','cost':len(n.ids)*0.08+n.derivations*0.18}
                    analysis['analysis_id']=fingerprint([e.id,n.pos,n.ids,n.feats])[:24]
                    # Exact lexical/macro aliases share a derivation key; no duplicate probability mass.
                    analysis['derivation_key']=fingerprint([e.lemma,n.pos,n.mids,n.feats])[:24]
                    found[analysis['analysis_id']]=analysis
                    if len(found)>=self.max_candidates:budget=True;break
                if len(n.ids)>=self.max_steps:
                    if n.surface!=target:budget=True
                    continue
                for cls in self._classes(n,e):
                    for r in self.by_class.get(cls,()):
                        if e.pos=='PROPN' and not n.ids and apostrophe<0 and 'NoQuote' not in e.attrs and cls in {'hlE','ylE','vtE','bfE'}:continue
                        for mid in r['morpheme_ids']:
                            transitions=self._transition(n,e,r,mid)
                            if not transitions:continue
                            s,trace=self._changed_stem(n,e,r,mid);surface=s+r['surface']
                            if not self._prefix_ok(n,e,r,mid,surface,target):continue
                            if not self._next_ok(n,r,mid):continue
                            if r['generator_policy']=='EXACT_LEXICAL_BASES_ONLY' and (n.surface,surface) not in self.licenses[r['id']]:continue
                            ctx=self._context(n,e,r,mid,s,target)
                            if n.paradigm=='IMP' and r['id'] in {f'ksE{i:04d}' for i in range(49,57)}:ctx['agreement_paradigm']='IMP_POLITE'
                            if not self._local_ok(r,ctx):continue
                            # Capture an executable surface boundary, not a guessed substring split.
                            step={'record_id':r['id'],'morpheme_id':mid,'before':n.surface,'realized_stem':s,'suffix':r['surface'],'after':surface,'rules':list(trace)}
                            for p,phase,f,par,num,poss,cop,deriv in transitions:
                                node=Node(surface,p,phase,n.ids+(r['id'],),n.mids+(mid,),n.contexts+(ctx,),n.traces+(step,),feat_tuple(f),par,num,poss,cop,deriv)
                                stack.append(node)
            if budget:break
        analyses=sorted(found.values(),key=lambda a:(a['cost'],a['lemma'],a['output_pos'],a['analysis_id']))
        result={'raw':raw,'normalized':normalized,'status':'ANALYZED' if analyses else 'UNRESOLVED','search_complete':not budget,
                'visited_nodes':visited_nodes,'analyses':analyses,'ranking':'STRUCTURAL_COST_NOT_CONTEXTUAL_PROBABILITY','manifest':self.manifest()}
        self._cache[word]=result
        return result
