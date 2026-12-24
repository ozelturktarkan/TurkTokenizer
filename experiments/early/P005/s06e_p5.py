"""P5: traceable output repairs and separately gated bare-object experiment."""
import json
from bootstrap import ROOT
from s06e_p4 import Tokenizer as P4,Codec as P4Codec,VERSION as P4_VERSION
from export_schema_p5 import project_output,annotate_word_container,COMPONENTS,VERSION as EXPORT_VERSION
from planner_s06e_p5 import LicensedBarePlanner
from r5.engine import fingerprint

VERSION='S06E-P5-BoundedRepairs-v0.1.0'
LOCAL=ROOT/'results_repair_p5'

class Tokenizer(P4):
    def __init__(self,export_components=COMPONENTS,bare_objects=False,licensed_lemmas=None,**kwargs):
        base={'head_strength':1.,'rank_strength':.25,'rank_variant':'selected_head'}
        base.update(kwargs);super().__init__(**base)
        self.export_components=frozenset(export_components);self.bare_objects=bare_objects
        if self.export_components-COMPONENTS:raise ValueError('UNKNOWN_EXPORT_COMPONENT')
        if bare_objects:
            if licensed_lemmas is None:
                licensed_lemmas=json.loads((LOCAL/'nominal-licenses.json').read_text(encoding='utf-8'))['licensed_lemmas']
            old=self.context_selector.planner
            self.context_selector.planner=LicensedBarePlanner(frames=old.frames,beam=old.beam,licensed_lemmas=licensed_lemmas)
            self.context_selector.context_fingerprint=fingerprint([self.context_selector.context_fingerprint,'P5_BARE_FINAL_ONLY',sorted(licensed_lemmas)])
    def _finish(self,out):
        result=project_output(super()._finish(out),self.export_components)
        result['tokenizer_version']=VERSION
        result['experiment'].update(P5_output_projection=EXPORT_VERSION,P5_bare_objects=self.bare_objects,
            P5_reference_planners_unchanged=True,P5_old_confidence_pilot_applied=False)
        return result
    def analyze_word(self,word,n_best=None):
        out=super().analyze_word(word,n_best)
        annotate_word_container(out,self.export_components);out['tokenizer_version']=VERSION
        out['output_feature_projection']=EXPORT_VERSION
        return out

class Codec(P4Codec):
    def __init__(self,policy='selective',**kwargs):
        super().__init__(policy=policy);self.native=Tokenizer(**kwargs)
    def encode_from_analysis(self,out,policy=None):
        if out.get('tokenizer_version')!=VERSION:raise ValueError('P5_CODEC_REQUIRES_P5_OUTPUT')
        encoded=super().encode_from_analysis({**out,'tokenizer_version':P4_VERSION},policy)
        encoded['P5_output_projection']=EXPORT_VERSION
        return encoded

def load_selected():
    selection=json.loads((LOCAL/'selection.json').read_text(encoding='utf-8'))
    if selection['status']!='EXPERIMENT_COMPLETE':raise ValueError('P5_NOT_VERIFIED')
    return Tokenizer(export_components=selection['export_components'],bare_objects=selection['bare_objects'])
