"""P135 design specification only. No dataset, native runner or model imports."""
import json, hashlib, itertools, datetime
from pathlib import Path
B=Path(__file__).resolve().parent
E=B.parent
ROOT=Path(r'C:/TurkTokenizer')
OLD=E/'P134-20261125'
REVIEW=E/'P134-HATA-NULL-INCELEMESI-20261125'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,x): (B/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
pins=read(REVIEW/'kaynak-makbuzu.json')['files_sha256'].copy()
for p,h in pins.items(): assert sha(Path(p))==h,p
for p in list(REVIEW.glob('*'))+[ROOT/'AGENTS.md',E/'AGENTS.md',ROOT/'README-STABLE.md',ROOT/'DEVAM-NOKTASI-P134-HATA-NULL.md',ROOT/'DEVAM-NOKTASI-P134.md',ROOT/'DEVAM-NOKTASI-P134-PAKET.md',OLD/'protocol.json',OLD/'data/selection.json',OLD/'data/sentinels.json']:
    if p.is_file(): pins[str(p)]=sha(p)
lock=read(ROOT/'releases/p21-stable/lock.json')
p21={str(ROOT/p):h for p,h in lock['files_sha256'].items()}
for p,h in p21.items(): assert sha(Path(p))==h,p
save('kaynak-makbuzu.json',dict(at=now(),files_sha256=pins,P21_files_sha256=p21))
old=read(OLD/'protocol.json')
base=['ressam','yazar','memur','Belirtilmedi']
perms=list(itertools.permutations(base))
rot=[base[k:]+base[:k] for k in range(4)]
allrows=[json.loads(s) for s in (OLD/'results/all-416-questions.jsonl').read_text(encoding='utf-8').splitlines()]
diag=[r for r in allrows if r['cohort']=='diagnostic']
focus=[r for r in diag if r['actor']=='ressam' and not r['owner_present'] and r['role']=='subject']
guards=[r for r in diag if r not in focus]
assert (len(diag),len(focus),len(guards))==(128,16,112)
sel=read(OLD/'data/selection.json')
save('referans-secimi.json',dict(old_diagnostic_ids=[r['id'] for r in diag],focus_ids=[r['id'] for r in focus],guard_ids=[r['id'] for r in guards],sentinel_ids=read(OLD/'data/sentinels.json'),old_288_archive_only_ids=sel['regression_ids'],historical_watchlists=sel['watchlists'],old_SF_error_ids=[r['id'] for r in focus if r['predictions']['SF']!=r['target']],K_extra_id='diag:C03:VSO:subject:R2',no_new_predictions=True))
cells=[]
for actor,obj,present in itertools.product(['ressam','yazar'],['resim','tahta'],[True,False]):
    cells.append(dict(actor=actor,object=obj,owner_present=present,roles=['subject','owner'],owner_value='memur' if present else 'NO_OVERT_OWNER',subject_answer_design=actor,owner_answer_design='memur' if present else 'Belirtilmedi',label_status='AGENT_SYNTHETIC_DESIGN_NOT_INDEPENDENT_HUMAN_GOLD'))
save('tasarim-hucreleri.json',cells)
p={
'id':'P135-SF-OPTION-ORDER-CASE-DISPLAY-PLAN','date':'2026-11-25','status':'PLAN_ONLY_PENDING_DATA_AND_RUNNER',
'objective':'Separate option placements, source word order, actor/verb capitalization and span/G0 display using frozen SF and existing N weights.',
'authorized_now':{'plan':True,'static_plan_checks':True,'working_dataset':False,'runner':False,'native_calls':False,'model_inference':False,'training':False},
'model':old['model'],'frozen':old['frozen'],
'instruction':old['arms']['SF']['instruction'],
'no_K_U_or_new_instruction':True,
'source_contract':{'full_context_distractors':old['factorial']['full_context_distractors'],'native':'Frozen P21/P119/P128, actual raw sentence casing; no invented keys or binding values. Future preparation only.','query_router':'Frozen P132 public question and full context before renderer; C3 from generator never supplied.','SF_reference':'Exact P134 SF renderer, instruction, raw clause, evidence and fallbacks.','answer_labels':'Source-derived values; no target/letter/generator identity/D answer reaches view generator.','absence':'NO_OVERT_OWNER remains explicit in every view and both question roles; VAR subject independent of owner absence. UNKNOWN is not absence.','candidate_keys':'Original keys and source spans remain in audit metadata in every arm. No null filling, registry edit, candidate filter or forced capitalization normalization.'},
'display_factorial':{
 'P':{'1':'Show exact source span references in Olay kanıtı and Alan kanıtı, as SF.','0':'Hide only numeric source span parentheticals (Ck:start-end) from model view; retain original event IDs, raw role values and full source metadata.'},
 'G':{'1':'Show existing G0_kök=tek/çoklu/uygulanmaz exactly.','0':'Hide only the full G0_kök subfield from model view; never replace çoklu with tek or discard candidates.'},
 'arms':{'SF':{'P':1,'G':1},'P0':{'P':0,'G':1},'G0':{'P':1,'G':0},'P0G0':{'P':0,'G':0}},
 'naming':'G0 is an arm name meaning hide G display, not a change to the native G0 analysis. Use P0G0 label only with this legend.',
 'preserve':['SF instruction','raw selected clause','event ID','role values','requested role and matching trace','VAR/YOK/BELİRSİZ state','explicit owner absence phrase','question','choice list and order','fallback path'],
 'unknown':'Respect original fallback and undefined fields; do not synthesize a known role or absence. Mark noneligible comparisons; no dropping or forced C3.',
 'length_caveat':'Hiding a display field changes active length and downstream positions. P/G contrasts estimate the full presentation change; not pure semantic metadata effect. No filler, internal masked pads or hand-set position IDs.'},
'blocks':{
 'A':{'name':'Full option permutation; exact SF only','objects':['resim','tahta'],'actor':'ressam','owner_present':False,'role':'subject','orders':['VSO','SVO'],'casing':'Natural P134 casing; byte-identical four old contexts.','permutations':24,'views':['SF'],'planned_rows':96,'formula':'2 objects * 2 orders * 24 permutations','question_role':'SUBJECT','identification':'Every actor position has all 3 alternative absence positions and both orders of other two distractors. Off-diagonal 4x4 layout, not independent unrestricted 4x4. No outcome-based subset selection.'},
 'B':{'name':'Order x actor-case x verb-case x spans x G0 display','objects':['resim','tahta'],'actor':'ressam','owner_present':False,'role':'subject','orders':['VSO','SVO'],'actor_case':['ressam','Ressam'],'verb_case':['sildi','Sildi'],'display':['SF','P0','G0','P0G0'],'options':rot,'raw_contexts':16,'planned_rows':256,'formula':'2 objects * 2 orders * 2 actor cases * 2 verb cases * 4 rotations * 4 views','raw_templates':{'VSO':'{verb} {actor} {object_acc}.','SVO':'{actor} {verb} {object_acc}.'},'object_acc':{'resim':'resmi','tahta':'tahtayı'},'question_fixed':{'resim':'Resmi kim sildi?','tahta':'Tahtayı kim sildi?'},'natural_bridge':{'VSO':{'actor':'ressam','verb':'Sildi'},'SVO':{'actor':'Ressam','verb':'sildi'}},'synthetic_case_warning':'The other combinations intentionally include lowercase sentence starts or interior capitals. Treat as diagnostics, not natural-text accuracy.'},
 'C':{'name':'Role and owner guards','source':'All P134 diagnostic rows except the 16 focused ressam/absent/subject rows.','old_option_rows':112,'views':['SF','P0','G0','P0G0'],'planned_rows':448,'formula':'112 * 4','coverage':{'subject_owner_present':32,'subject_yazar_owner_absent':16,'owner_present':32,'owner_absent':32},'casing':'Original natural case only; no claim that capitalization results generalize to all guards.'}},
'options':{'base':base,'all_permutations_lexicographic_base_index':perms,'B_C_rotations':rot,'same_texts_in_every_panel':True,'fully_crossed_only_in_A':True,'no_choice_mask_or_D_patch':True},
'budget':{'A':96,'B':256,'C':448,'A_B_shared_SF_rows':16,'unique_main_calls':784,'public_option_rows':256,'main_by_view':{'SF':256,'P0':176,'G0':176,'P0G0':176},'paired_four_view_option_rows':176,'extra_permutation_SF_only_rows':80,'original_contexts':16,'new_case_contexts':12,'total_raw_contexts':28,'context_role_cases':44,'semantic_actor_object_presence_cells':8,'semantic_role_questions_ignoring_order_case_choices':16,'main_categories':{'subject_owner_absent':400,'subject_owner_present':128,'owner_present':128,'owner_absent':128},'start_sentinels':16,'end_sentinels':16,'sentinel_view':'SF only','sentinel_pairs':16,'total_model_calls_future_only':816,'old_288_extra_calls':0,'new_models':0,'training_steps':0,'automatic_repeats':0,'deduplication':'A/B overlap by source/question/choices/view identity; one physical call referenced by both blocks. Verify exactly 16; all other collisions recorded, not silently dropped.'},
'metrics':{
 'all_rows':['four logits','predicted letter and text','correctness','gold-minus-best-other margin','gold-minus-Belirtilmedi for nonabsence targets','Belirtilmedi-minus-best-other for absence targets','ties','source/query/route/field states','render/token/mask/position hashes','active length','question/choice/readout token positions'],
 'A':['4x4 off-diagonal actor-position by absence-position matrix (2 distractor orders per cell), separately by object/order','actor fixed: compare all absence placements, average or stratify other distractor order','absence fixed: compare all actor placements','exact other-distractor swap at fixed actor/absence positions','answer-text consistency across all 24, robust-correct blocks, worst layout, all failures; permutations not IID'],
 'B':['order SVO-VSO with object/cases/choices/P/G fixed','actor capitalization with verb/order/choices/P/G fixed; P0G0 is metadata-free display contrast','verb capitalization with actor/order/choices/P/G fixed','P0-SF and P0G0-G0 (span display at each G level)','G0-SF and P0G0-P0 (G display at each P level)','order x actor-case, order x verb-case, order x P, order x G and P x G differences of matched contrasts','natural P134 VSO-SVO gap as historical bundled contrast, not pure order'],
 'C':['each modified display minus SF: fixes/breaks/unchanged by subject owner-present/absent and owner-present/absent','all old SF eight failures and K extra case, plus correct matched neighbors','unknown/fallback count and source correctness separately from model errors'],
 'reporting':'Per-cell denominators and exact IDs; raw logits are not calibrated confidence. No pooled independent success rate, permutation IID interval or single omnibus p-value.',
 'contrast_eligibility':'For clean P0G0 order pairs all prompt bytes except selected raw sentence line must match. Same active length and question/choices/readout positions required for length-controlled claim. If either fails, label as unresolved coupled contrast; never silently equalize with content padding.'},
'runtime':old['runtime'],
'run_contract':{'inherited_runtime_scope':'Only shape, mask, position, dtype, library versions and readout are inherited. P134 three-arm scheduler/budget/check instructions are superseded by this plan.','physical_shape':[1,512],'no_dynamic_padding_or_truncation':True,'schedule':'16 SF start sentinels, A (96), B excluding 16 already observed A inputs (240), C (448), same 16 SF end sentinels. Freeze IDs/order in preparation before outputs.','archive_replay':'All 128 original SF diagnostic physical inputs reproduced exactly in main; compare four logits, probabilities, answer, tie and shape to P134. Sixteen sentinels also compare to archive; 16 start/end pairs exact.','drift':'Preserve partial results and stop on technical mismatch; no automatic repeats.','checkpoints':'Same existing N; tensor hash before/after and checkpoint hash. No optimizer/backward/calibration.','future_user_launch':'Only if later requested, prepare BASLAT.cmd for user manual launch. Agent does not start or monitor now.'},
'preparation_gates':[
'Only plan artifacts now. Future data/code in a new P135 run directory; no old overwrites.',
'Query/native inputs use actual raw case, full contexts and frozen kernels; verified caches first. Inventory missing native requests before future execution. No native call performed here.',
'Enforce reference/public split; no gold labels in parsers/renderers. All expected subject fields VAR; owner absence explicit; no unknown-to-absence coercion.',
'256 unique public option rows, 784 physical views, 16 A/B overlaps and 28 contexts checked by construction and exact hashes; template factor changes only allowed spans.',
'Each 24-permutation block has 24 unique layouts, 6 of each actor/absence letter, 2 of every allowed actor/absence pair and both distractor orders.',
'B full 2x2x2 order/case grid; P0G0 paired order body byte-equality except raw clause; assess full tokenizer lengths and downstream positions for every matched pair.',
'P/G transforms only audited display fields; native canonical candidates, source spans and owner state unchanged across views; absence phrase retained in all four views.',
'No confidence threshold or outcome-based casing/layout/length selection. If design-only mechanical revisions are necessary, version and freeze before any model calls.',
'All planned prompt tokens <=512, mask/readout/space-prefixed label IDs and tensor buffer verified. No arbitrary padding fillers or position hacks. Length checks are future work, not passed now.',
'All 128 natural SF inputs plus 16 sentinels byte/token/mask/position exact to archive. Old 288 remain archival, not a new presentation regression pass.',
'Negative source/ambiguous route/unknown-role fixtures, absent owner and licensed zero morphology contracts tested without model; no mutation of nulls.',
'Input provenance and overlap with seen P131/P132/P133/P134 logged; existing family reuse declared; closed TEST untouched.',
'Preparation-only checks cannot import or load the model. Working preflight output is excluded from immutable ready input hashes.'
],
'decision':{'intent':'Diagnostic attribution first; no production promotion or automatic next run.','SF_reference':'Keep SF unchanged; new P/G displays are diagnostic ablations, not replacements.','candidate_signal':'A display may justify separately requested broader regression only if it fixes >=1 original SF error and causes zero SF-to-view losses separately in subject-owner-present, owner-present and owner-absent guards. Report all other subject losses and worst layouts; never select a best permutation.','if_only_case_or_layout_changes_help':'Treat as representation/position sensitivity; no evidence that a linguistic role rule has been learned.','if_effect_survives_clean_order_contrast':'Evidence for source-sequence sensitivity conditional on fixed case/evidence/length; not an internal mechanism proof.','if_only_full_SF_has_order_gap':'Supports a contribution from visible spans/G0 or interaction, with explicit length caveat; no native dictionary-failure claim.','later':'Full seen regression and then overlap-audited unseen families only after a new request; training separate. Preserve overt owner absence throughout.'},
'limits':['Known-error-derived synthetic diagnostic; not independent human-validated evaluation.','Only two objects, one verb and one overt owner; case factorial limited to ressam/owner-absent subject.','All24 choices only crossed with natural SF in block A; no all24 x case x display interaction claim.','P/G removal also changes active length and downstream token positions. Pure metadata content effects are not identified.','Frozen total width is not equal active length; clean order/case claims must disclose tokenizer position checks.','No null repair is indicated by P134; pending registry annotations outside these paths remain out of scope.'],
'executed_now':{'new_model_calls':0,'new_native_calls':0,'training_steps':0,'new_checkpoints':0,'working_dataset_created':False,'runner_created':False,'tokenizer_prompt_validation':'NOT_RUN_NEW_PROMPTS_NOT_CREATED'}
}
# Keep only runtime values needed by this plan, not the P134 scheduler or budget.
p['runtime']={k:old['runtime'][k] for k in ['shape','padding','pad_token_id','mask','position_ids','readout','batching','precision','versions','identity','output_label_contract']}
save('protocol.json',p)
print(json.dumps({'status':'PLAN_SPEC_WRITTEN','source_pins':len(pins),'P21_files':len(p21),'planned_main':784,'planned_total':816,'new_model_calls':0,'new_native_calls':0,'training_steps':0},ensure_ascii=False))
