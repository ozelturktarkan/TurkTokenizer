"""Fast fixture and input-contract checks only. No fitting and no evaluation run."""
from a23.runtime import Scores
from codec_p21 import Tokenizer as Codec
from typed_candidates_p21 import Analyzer
from experiments.p182_object_scope.model import ACC,POSS,Observations,Scorer,pair
from experiments.p182_object_scope.pilot import focus
from experiments.p182_object_scope.training import READERS,aligned,blocks,relation


def tok(idx,raw,root,pos,feats,head,rel):
    return [str(idx),raw,root,pos,"_",feats,str(head),rel,"_","_"]


def check():
    verb = tok(2,"çözmek","çöz","VERB","VerbForm=Vnoun",0,"root")
    noun = tok(1,"düğümü","düğüm","NOUN","Case=Acc|Number=Sing",2,"obj")
    assert relation(noun,verb,[])==(ACC,"simple_object",[])
    modifier = tok(1,"süt","süt","NOUN","Case=Nom|Number=Sing",2,"nmod:poss")
    head = tok(2,"ürünleri","ürün","NOUN","Case=Nom|Person[psor]=3|Number[psor]=Sing|Number=Plur",3,"obj")
    assert relation(head,verb,[modifier])==(POSS,"compound_object",["1"])
    assert relation(noun,verb,[modifier]) is None
    assert relation(noun,None,[]) is None
    assert relation(head,verb,[]) is None
    assert aligned("düğümü çözmek",[noun,verb])=={"1":(0,6),"2":(7,13)}
    assert aligned("düğümü çözme",[noun,verb])=={}
    for path in READERS:
        _,meta,rows = next(blocks(path))
        assert path.name.endswith("-ud-train.conllu") and meta["sent_id"] and aligned(meta["text"],rows)
    obs = Observations(Analyzer(),Codec())
    for t in focus().values():
        keys = pair(t["expected"])
        assert keys and obs.ids(t["word"],keys),t["word"]
        assert t["expected"]==keys[int(t["group"]=="hedef")]
    assert pair('["su","NOUN",[["POSS_3_SING","-"],["CASE_ACC","-"]],"NOUN"]') is None
    # No fitted weights are needed to exercise the actual score update.
    class Parent:
        def score(self,words,index,keys):
            return Scores((5.,4.,3.),(5.,4.,3.),(0.,0.,0.))
    scorer = object.__new__(Scorer)
    scorer.parent,scorer.obs = Parent(),obs
    scorer.weights = {"bias":3.}
    keys = (*pair('["düğüm","NOUN",[["CASE_ACC","-"]],"NOUN"]'),'["başka","NOUN",[],"NOUN"]')
    score = scorer.score(("düğümü","çözmek"),0,keys)
    assert score.total[1]>score.total[0] and score.total[2]==3. and score.local==(5.,4.,3.)
    print("Hazırlık kontrolü geçti. 11 hedef ve 2 karşı örnekte iki fiziksel ek ID doğrulandı.")
