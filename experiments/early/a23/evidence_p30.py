"""P28's two A2 messages, with document-stable TRAIN pair potentials."""
from a23.evidence_p28 import RoleEvidence as OriginalEvidence, RecordingScorer, FEATURES
from a23.stability_p30 import TableCompatibility, np
from a23.model_p27 import verify_dependencies
from training_controls.architecture_p30.common import ROOT, RESULTS, VERSION, read, digest


class RoleEvidence(OriginalEvidence):
    def __init__(self, scorer):
        super().__init__(scorer)
        path = RESULTS / 'reliability/manifest.json'; manifest = read(path)
        verify_dependencies(manifest['dependencies_sha256'])
        if manifest['version'] != VERSION or manifest['base_scorer_id'] != scorer.model_id or manifest['a1_contract_id'] != scorer.a1_contract_id:
            raise ValueError('P30_EVIDENCE_COMPONENT_MISMATCH')
        table_path = RESULTS / 'reliability/matrices.npz'
        if digest(table_path) != manifest['matrices_sha256']:
            raise ValueError('P30_TABLE_CHANGED')
        with np.load(table_path, allow_pickle=False) as data:
            self.compatibility = TableCompatibility(manifest['vocabulary'], data['stable'])
        self.model_id = 'P30-EVIDENCE:'+digest(path)+':'+digest(ROOT/'a23/evidence_p30.py')+':'+digest(ROOT/'a23/stability_p30.py')
