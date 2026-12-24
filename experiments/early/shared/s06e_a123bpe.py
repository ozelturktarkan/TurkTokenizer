"""A123 scoring and abstention with exactly the frozen R5 BPE/vocabulary IDs."""
from s06e_r5bpe import Tokenizer as R5Codec
from s06e_r4bpe import protected_spans
from s06e_a123 import Tokenizer as Native, VERSION as NATIVE_VERSION

VERSION='S06E-A123BPE-v1'


class _LazyNative:
    def __init__(self,arm,weights,a2):self.config=(arm,weights,a2);self.runtime=None
    def analyze_sentence(self,text):
        if self.runtime is None:self.runtime=Native(*self.config)
        return self.runtime.analyze_sentence(text)


class Tokenizer(R5Codec):
    def __init__(self,arm='large',weights=None,a2=None,policy='selective'):
        super().__init__(policy)
        self.a123_arm=arm;self.a123_weights=weights;self.a123_a2=a2
        self.native=_LazyNative(arm,weights,a2)

    def manifest(self):
        out=super().manifest()
        out.update(id=VERSION,morphology_base=NATIVE_VERSION,historical_R5_ids_unchanged=True,
                   A1_arm=self.a123_arm,component_weights=self.a123_weights,A2=self.a123_a2,
                   full_path_confidence_calibrated=False)
        return out

    def encode_from_analysis(self,output,policy=None):
        if output.get('tokenizer_version')!=NATIVE_VERSION:raise ValueError('A123_EXPECTS_A123_OUTPUT')
        text=output['raw'];spans=[];ids=[];cursor=0;protected=protected_spans(text)
        def append(start,end,item,index=None):
            offset=len(ids);ids.extend(item['input_ids'])
            spans.append({'start':start,'end':end,'token_index':index,'id_start':offset,'id_end':len(ids),**item})
        for i,t in enumerate(output['tokens']):
            start,end=t['start'],t['end']
            if not cursor<=start<=end<=len(text) or text[start:end]!=t['raw']:raise ValueError('INVALID_RAW_SPANS')
            if start>cursor:
                append(cursor,start,{'route':'BPE','reason':'LAYOUT','input_ids':self.encode_bytes(text[cursor:start].encode('utf-8')),'analysis_id':None})
            forced=next((why for lo,hi,why in protected if lo<end and hi>start),None)
            append(start,end,self.route_token(t,forced,policy),i);cursor=end
        if cursor<len(text):
            append(cursor,len(text),{'route':'BPE','reason':'LAYOUT','input_ids':self.encode_bytes(text[cursor:].encode('utf-8')),'analysis_id':None})
        assert self.decode(ids)==text
        return {'raw':text,'input_ids':ids,'spans':spans,'tokenizer_version':VERSION,'policy':policy or self.policy,
                'lossless':True,'morphology_decisions_changed':False}

    def analyze_sentence(self,text,include_native=False):
        result=super().analyze_sentence(text,include_native)
        result['tokenizer_version']=VERSION
        return result


def load_selected(policy='selective'):
    from s06e_a123 import verified_selection
    seal=verified_selection();config=seal['selected_config']
    return Tokenizer(config['arm'],config['weights'],seal['A2_config'],policy)
