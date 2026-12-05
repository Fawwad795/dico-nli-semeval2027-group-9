"""Retrospective, deterministic error analysis for the English DiCo-NLI track.

The category families were specified in issue 25 before the final runs. These
exact word lists and implementation were written on 2026-12-03, after the final
predictions were available. They must not be presented as preregistered lists.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
import random
import numpy as np
import pandas as pd

from .analysis import PAIR_OUTCOMES, analyze_predictions
from .data import LABELS, Instance
from .eda import tokens
from .stats import tag_subgroups

NUMERALS = frozenset('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion'.split())
QUANTIFIERS = frozenset('all every each some any many much few fewer several most more less least little no none both either neither another enough'.split())
PREPOSITIONS = frozenset('aboard about above across after against along among around as at before behind below beneath beside between beyond by despite down during except for from in inside into near of off on onto out outside over past since through throughout to toward towards under underneath until up upon via with within without'.split())
FACTORS = ('numeral_or_quantifier', 'preposition_difference', 'one_word_substitution', 'containment')
CONFUSIONS = ('direction_flip', 'granularity', 'spurious_relation', 'missed_relation')


def confusion_type(gold: str, predicted: str) -> str | None:
    if gold not in LABELS or predicted not in LABELS:
        raise ValueError('unknown label')
    if gold == predicted:
        return None
    if gold == 'NEGATIVE_OTHER':
        return 'spurious_relation'
    if predicted == 'NEGATIVE_OTHER':
        return 'missed_relation'
    if 'EQUIVALENCE' in (gold, predicted):
        return 'granularity'
    return 'direction_flip'


def data_factors(instance: Instance) -> set[str]:
    a, b = set(tokens(instance.text1)), set(tokens(instance.text2))
    both = a | b
    result = set()
    if any(any(char.isdigit() for char in token) for token in both) or both & (NUMERALS | QUANTIFIERS):
        result.add('numeral_or_quantifier')
    if (a ^ b) & PREPOSITIONS:
        result.add('preposition_difference')
    if len(a - b) == len(b - a) == 1:
        result.add('one_word_substitution')
    if a and b and (a <= b or b <= a):
        result.add('containment')
    return result


def error_table(instances: Sequence[Instance], predictions_by_system: Mapping[str, Mapping[int, Mapping[str, str]]], train: Sequence[Instance]) -> pd.DataFrame:
    instances = list(instances)
    subgroups = tag_subgroups(instances, train, length_bucket_boundaries=(4, 7)).set_index('instance_id')
    rows = []
    for inst in instances:
        factors = data_factors(inst)
        tags = subgroups.loc[inst.instance_id]
        row = {'instance_id': inst.instance_id, 'pair_id': inst.pair_id, 'reverse_pair_id': inst.reverse_pair_id or '', 'text1': inst.text1, 'text2': inst.text2, 'gold_label': inst.label, 'cue_status': tags.cue_status, 'phrase_overlap': tags.phrase_overlap, 'total_words': tags.total_words, 'length_bucket': tags.length_bucket}
        row.update({factor: factor in factors for factor in FACTORS})
        rows.append(row)
    frame = pd.DataFrame(rows).set_index('instance_id', drop=False)
    for system, seeds in predictions_by_system.items():
        for seed, predictions in seeds.items():
            pair, per_instance = analyze_predictions(instances, predictions)
            prefix = f'{system}__{seed}__'
            per_instance = per_instance.set_index('instance_id')
            frame[prefix+'prediction'] = per_instance.predicted_label
            frame[prefix+'correct'] = per_instance.is_correct
            frame[prefix+'confusion'] = [confusion_type(g, p) for g,p in zip(frame.gold_label, frame[prefix+'prediction'])]
            pairmap = dict(zip(pair.pair_id, pair.outcome)) if not pair.empty else {}
            frame[prefix+'pair_outcome'] = frame.pair_id.map(pairmap).fillna('no pair')
        columns = [f'{system}__{seed}__correct' for seed in seeds]
        frame[f'{system}__stable_error'] = ~frame[columns].any(axis=1)
    return frame.reset_index(drop=True)


def category_rates(frame: pd.DataFrame) -> pd.DataFrame:
    records=[]
    for col in frame.columns:
        if not col.endswith('__correct'):
            continue
        system, seed, _ = col.rsplit('__', 2)
        pre=f'{system}__{seed}__'
        error=~frame[col].astype(bool)
        for cat in CONFUSIONS:
            eligible = frame.gold_label.isin(('FORWARD_ENTAILMENT','BACKWARD_ENTAILMENT')) if cat=='direction_flip' else (frame.gold_label.eq('NEGATIVE_OTHER') if cat=='spurious_relation' else frame.gold_label.ne('NEGATIVE_OTHER'))
            records.append((system,int(seed),'confusion',cat,int(frame.loc[eligible,pre+'confusion'].eq(cat).sum()),int(eligible.sum())))
        pairs=frame[frame[pre+'pair_outcome'].ne('no pair')].drop_duplicates('pair_id')
        for cat in PAIR_OUTCOMES:
            records.append((system,int(seed),'pair_outcome',cat,int(pairs[pre+'pair_outcome'].eq(cat).sum()),len(pairs)))
        for cat in FACTORS:
            mask=frame[cat].astype(bool)
            records.append((system,int(seed),'factor',cat,int((error & mask).sum()),int(mask.sum())))
        for field in ('cue_status','phrase_overlap','length_bucket'):
            for value in sorted(frame[field].dropna().unique()):
                mask=frame[field].eq(value)
                records.append((system,int(seed),field,str(value),int((error & mask).sum()),int(mask.sum())))
    result=pd.DataFrame(records,columns=['system','seed','axis','category','numerator','denominator'])
    result['rate']=result.numerator / result.denominator.replace(0, np.nan)
    return result


def _draw(frame: pd.DataFrame, n: int, rng: random.Random) -> pd.DataFrame:
    ordered=frame.sort_values('instance_id')
    return ordered.loc[rng.sample(list(ordered.index), min(n,len(ordered)))]


def sample_examples(table: pd.DataFrame, system: str, per_category: int = 2, seed: int = 13) -> pd.DataFrame:
    rng=random.Random(seed); parts=[]
    stable=table[table[f'{system}__stable_error']]
    for category in CONFUSIONS + FACTORS:
        mask=stable[f'{system}__{seed}__confusion'].eq(category) if category in CONFUSIONS else stable[category].astype(bool)
        sample=_draw(stable[mask],per_category,rng).copy()
        sample.insert(0,'category',category); parts.append(sample)
    return pd.concat(parts,ignore_index=True)


def demo_cases(table: pd.DataFrame, single: str, sym: str, seed: int = 13) -> pd.DataFrame:
    rng=random.Random(seed); pre=f'{single}__{seed}__'; out=f'{sym}__{seed}__'
    groups={
        'correct_in_both_orders': table[out+'pair_outcome'].eq('both_directions_correct'),
        'single_inconsistent_sym_correct': table[pre+'pair_outcome'].str.startswith('inconsistent') & table[out+'pair_outcome'].eq('both_directions_correct'),
        'stable_error': table[f'{sym}__stable_error'],
        'negative_on_reversible': table[out+'pair_outcome'].ne('no pair') & table[out+'prediction'].eq('NEGATIVE_OTHER') & table['reverse_pair_id'].map(table.set_index('instance_id')[out+'prediction']).eq('NEGATIVE_OTHER'),
    }
    parts=[]
    for name,mask in groups.items():
        sample=_draw(table[mask].drop_duplicates('pair_id'),1,rng).copy()
        sample.insert(0,'demo_group',name); parts.append(sample)
    return pd.concat(parts,ignore_index=True)


def ambiguity_sample(table: pd.DataFrame, system: str, size: int = 40, seed: int = 13) -> pd.DataFrame:
    sample=_draw(table[table[f'{system}__stable_error']],size,random.Random(seed)).copy()
    for judge in ('ahmad','shaheer'):
        sample[f'{judge}_judgment']=''; sample[f'{judge}_reason']=''
    return sample


def agreement(judge_a, judge_b, bootstrap_samples=10000, seed=13):
    a=np.asarray(judge_a); b=np.asarray(judge_b)
    if len(a)!=len(b) or not len(a) or not set(a).union(b)<=set((0,1,2)):
        raise ValueError('judgments must have equal nonzero lengths and use 0, 1, 2')
    def calc(x,y):
        matrix=np.zeros((3,3),dtype=int)
        np.add.at(matrix,(x,y),1)
        weights=np.abs(np.subtract.outer(np.arange(3),np.arange(3)))/2
        observed=(matrix*weights).sum()/len(x)
        expected=(np.outer(matrix.sum(axis=1),matrix.sum(axis=0))*weights).sum()/len(x)**2
        return matrix, (1-observed/expected if expected else np.nan)
    a=a.astype(int); b=b.astype(int); matrix,kappa=calc(a,b)
    rng=np.random.default_rng(seed); draws=[]
    for _ in range(bootstrap_samples):
        indices=rng.integers(0,len(a),size=len(a)); _, value=calc(a[indices],b[indices])
        if np.isfinite(value): draws.append(value)
    return {'table':matrix,'raw_agreement':float((a==b).mean()),'weighted_kappa':float(kappa),'bootstrap_interval':tuple(np.quantile(draws,[.025,.975])) if draws else (np.nan,np.nan),'bootstrap_valid':len(draws)}


def changed_errors(table: pd.DataFrame, first: str, second: str, seeds=(13,42,1234)) -> pd.DataFrame:
    """Counts of errors corrected or introduced, by factor and target confusion type."""
    records=[]
    for seed in seeds:
        a=f'{first}__{seed}__'; b=f'{second}__{seed}__'
        for direction, mask, relevant in (
            ('corrected', ~table[a+'correct'] & table[b+'correct'], a),
            ('introduced', table[a+'correct'] & ~table[b+'correct'], b),
        ):
            records.append((seed,direction,'all',int(mask.sum())))
            for cat in FACTORS:
                records.append((seed,direction,cat,int((mask & table[cat]).sum())))
            for cat in CONFUSIONS:
                records.append((seed,direction,cat,int((mask & table[relevant+'confusion'].eq(cat)).sum())))
    return pd.DataFrame(records,columns=['seed','change','category','count'])


def negative_counts(table: pd.DataFrame) -> pd.DataFrame:
    records=[]
    for col in table.columns:
        if not col.endswith('__prediction'):
            continue
        system,seed,_=col.rsplit('__',2)
        negative=table[col].eq('NEGATIVE_OTHER')
        rev=table[table.reverse_pair_id.ne('')]
        pairids=set(rev.loc[rev[col].eq('NEGATIVE_OTHER'),'pair_id'])
        records.append({'system':system,'seed':int(seed),'reversible_pairs_with_negative':len(pairids),'negative_gold_predicted_negative':int((negative & table.gold_label.eq('NEGATIVE_OTHER')).sum()),'negative_gold_predicted_relation':int((~negative & table.gold_label.eq('NEGATIVE_OTHER')).sum()),'relation_gold_predicted_negative':int((negative & table.gold_label.ne('NEGATIVE_OTHER')).sum())})
    return pd.DataFrame(records)


def agreement_from_files(ahmad_path, shaheer_path, bootstrap_samples=10000, seed=13, second_judge='shaheer'):
    """Align independently completed judge CSVs by instance ID, then calculate agreement.
    ``second_judge`` names the second file's columns, ``<name>_judgment`` and ``<name>_reason``."""
    second=f'{second_judge}_judgment'
    ratings={'clearly right': 0, 'arguable': 1, 'likely wrong': 2}
    a=pd.read_csv(ahmad_path,keep_default_na=False)
    b=pd.read_csv(shaheer_path,keep_default_na=False)
    for frame, field, reason in ((a,'ahmad_judgment','ahmad_reason'),(b,second,f'{second_judge}_reason')):
        if 'instance_id' not in frame or field not in frame or reason not in frame or frame.instance_id.duplicated().any() or frame.instance_id.eq('').any():
            raise ValueError(f'invalid or duplicate instance IDs or missing {field}')
        frame[field]=frame[field].astype(str).str.strip().str.lower()
        if not frame[field].isin(ratings).all() or frame[reason].astype(str).str.strip().eq('').any():
            raise ValueError(f'{field} and reasons must be complete; choices are clearly right, arguable, or likely wrong')
    if set(a.instance_id)!=set(b.instance_id):
        raise ValueError('the two judge files contain different instance IDs')
    merged=a[['instance_id','ahmad_judgment']].merge(b[['instance_id',second]],on='instance_id',validate='one_to_one').sort_values('instance_id')
    result=agreement(merged.ahmad_judgment.map(ratings),merged[second].map(ratings),bootstrap_samples=bootstrap_samples,seed=seed)
    result['ahmad_counts']=merged.ahmad_judgment.value_counts().to_dict()
    result[f'{second_judge}_counts']=merged[second].value_counts().to_dict()
    return result
