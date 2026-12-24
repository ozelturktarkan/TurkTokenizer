"""Pure packing controls plus an explicitly USER-RUN tensor parity check."""
import ast
from pathlib import Path
from experiments.p162_id_selector.packing import batch_lists,TENSOR_FIELDS

BASE=Path(__file__).resolve().parent
ARCHIVE=BASE/'revisions/r0-before-bulk-packing/model.py'


def check():
    def model_class(path):
        tree=ast.parse(path.read_text(encoding='utf8'))
        return ast.dump(next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ContextSelector'),include_attributes=False)
    assert model_class(ARCHIVE)==model_class(BASE/'model.py'), 'P162_R1_MODEL_ARCHITECTURE_CHANGED'
    a=[2,2,[3,4],[2,3],2]
    b=[3,2,[1],[0],2]
    row={'encoded':{'context_ids':[[a,b],[],[a]],'candidate_ids':[b,a],
                    'shape_ids':[4,0,3],'index':0},'target_index':1}
    result=batch_lists([row,row])
    paths=[a,b,a,b,a,a,b,a,b,a]
    assert result['root']==[p[0] for p in paths]
    assert result['candidate_slots']==[3,4,8,9]
    assert result['owners']==[0,0,2,-1,-1,3,3,5,-1,-1]
    assert result['counts']==[2,2] and result['sentence_lengths']==[3,3]
    assert result['gold']==[1,1] and result['word_count']==6
    for i,path in enumerate(paths):
        n=len(path[2])
        assert result['events'][i][:n]==path[2] and result['types'][i][:n]==path[3]
        assert not any(result['events'][i][n:]) and not any(result['types'][i][n:])
    changed=batch_lists([{**row,'gold_key':'irrelevant','document':'different','base_total':[999,-999]}])
    assert changed==batch_lists([row])
    assert len(TENSOR_FIELDS)==10


def tensor_parity(rows,device):
    # Imported ONLY inside the user-run fit routine, never by --check.
    import importlib.util
    import torch
    from experiments.p162_id_selector.model import collate
    spec=importlib.util.spec_from_file_location('p162_r0_model_reference',ARCHIVE)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    old=module.collate(rows,device)
    new=collate(rows,device)
    assert old.keys()==new.keys()
    for name in old:
        if isinstance(old[name],torch.Tensor):
            assert old[name].dtype==new[name].dtype and torch.equal(old[name],new[name]),name
        else:
            assert old[name]==new[name],name
    return {'passed':True,'rows':len(rows),'path_occurrences':len(new['chain_lengths']),
            'tensors_bitwise_equal':True,'model_class_AST_unchanged':True,
            'old_tensor_construction_calls':2*len(new['chain_lengths'])+8,
            'new_tensor_construction_calls':len(TENSOR_FIELDS)}
