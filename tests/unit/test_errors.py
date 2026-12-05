import itertools
import pytest
from dico_nli.data import Instance, LABELS
from dico_nli.errors import confusion_type, data_factors, error_table, category_rates, agreement

@pytest.mark.parametrize('gold,pred', list(itertools.product(LABELS, repeat=2)))
def test_confusion_all_labels(gold, pred):
    expected = None if gold == pred else (
        'spurious_relation' if gold == 'NEGATIVE_OTHER' else
        'missed_relation' if pred == 'NEGATIVE_OTHER' else
        'granularity' if 'EQUIVALENCE' in (gold,pred) else 'direction_flip')
    assert confusion_type(gold, pred) == expected

def test_factors_and_near_misses():
    def instance(a,b): return Instance('1','p',a,b,'NEGATIVE_OTHER')
    assert 'numeral_or_quantifier' in data_factors(instance('two red cars','red cars'))
    assert 'numeral_or_quantifier' in data_factors(instance('12 birds','birds'))
    assert 'numeral_or_quantifier' not in data_factors(instance('someone','person'))
    assert 'preposition_difference' in data_factors(instance('on table','under table'))
    assert 'preposition_difference' not in data_factors(instance('on red table','on blue table'))
    assert 'one_word_substitution' in data_factors(instance('red car','blue car'))
    assert 'one_word_substitution' not in data_factors(instance('red car','car'))
    assert 'containment' in data_factors(instance('red car','car'))
    assert 'containment' not in data_factors(instance('red car','blue car'))

def test_rates_use_gold_eligible_denominators_and_pair_counts():
    dev=[Instance('a','p','a b','a','FORWARD_ENTAILMENT','b'),Instance('b','p','a','a b','BACKWARD_ENTAILMENT','a'),Instance('c','n','red car','blue car','NEGATIVE_OTHER')]
    pred={'system': {13:{'a':'EQUIVALENCE','b':'FORWARD_ENTAILMENT','c':'EQUIVALENCE'}}}
    frame=error_table(dev,pred,dev)
    rates=category_rates(frame)
    one=rates[(rates.system=='system') & (rates.seed==13)].set_index('category')
    assert one.loc['granularity','denominator']==2
    assert one.loc['granularity','numerator']==1
    assert one.loc['spurious_relation','denominator']==1
    assert one.loc['inconsistent_one_direction_correct','denominator']==1
    assert one.loc['one_word_substitution','denominator']==1
    assert frame.loc[frame.instance_id=='c','system__13__pair_outcome'].item()=='no pair'

def test_agreement_identical_and_reversed():
    result=agreement([0,1,2],[0,1,2],bootstrap_samples=100)
    assert result['raw_agreement']==1
    assert result['weighted_kappa']==1
    assert result['table'].trace()==3
    assert agreement([0,0,2,2],[2,2,0,0],bootstrap_samples=100)['weighted_kappa']==-1
    with pytest.raises(ValueError): agreement([0],[0,1])

def test_changed_errors_and_negative_pair_counts():
    from dico_nli.errors import changed_errors, negative_counts
    dev=[Instance('a','p','a b','a','FORWARD_ENTAILMENT','b'),Instance('b','p','a','a b','BACKWARD_ENTAILMENT','a'),Instance('c','n','red car','blue car','NEGATIVE_OTHER')]
    preds={'old':{13:{'a':'EQUIVALENCE','b':'BACKWARD_ENTAILMENT','c':'NEGATIVE_OTHER'}},'new':{13:{'a':'FORWARD_ENTAILMENT','b':'NEGATIVE_OTHER','c':'EQUIVALENCE'}}}
    table=error_table(dev,preds,dev)
    change=changed_errors(table,'old','new',seeds=(13,))
    assert change[(change.change=='corrected') & (change.category=='all')]['count'].item()==1
    assert change[(change.change=='introduced') & (change.category=='all')]['count'].item()==2
    neg=negative_counts(table).set_index('system')
    assert neg.loc['new','reversible_pairs_with_negative']==1
    assert neg.loc['new','negative_gold_predicted_relation']==1

def test_seeded_draws_and_negative_demo():
    from dico_nli.errors import sample_examples, ambiguity_sample, demo_cases
    dev=[Instance('a','p','two red birds','two birds','FORWARD_ENTAILMENT','b'), Instance('b','p','two birds','two red birds','BACKWARD_ENTAILMENT','a'), Instance('c','n','on cat','on dog','NEGATIVE_OTHER')]
    preds={'single':{13:{'a':'FORWARD_ENTAILMENT','b':'FORWARD_ENTAILMENT','c':'EQUIVALENCE'}},'sym':{13:{'a':'NEGATIVE_OTHER','b':'NEGATIVE_OTHER','c':'EQUIVALENCE'}}}
    frame=error_table(dev,preds,dev)
    assert sample_examples(frame,'sym').equals(sample_examples(frame,'sym'))
    assert ambiguity_sample(frame,'sym',2).equals(ambiguity_sample(frame,'sym',2))
    demo=demo_cases(frame,'single','sym')
    assert demo.loc[demo.demo_group.eq('negative_on_reversible'),'pair_id'].item()=='p'
    assert 'no pair' not in demo.loc[demo.demo_group.eq('negative_on_reversible'),'sym__13__pair_outcome'].tolist()

def test_unknown_label_rejected():
    with pytest.raises(ValueError): confusion_type('unknown','EQUIVALENCE')

def test_agreement_files_align_ids_and_reject_incomplete(tmp_path):
    import pandas as pd
    from dico_nli.errors import agreement_from_files
    a=tmp_path/'a.csv'; b=tmp_path/'b.csv'
    pd.DataFrame({'instance_id':['a','b','c'],'ahmad_judgment':['clearly right','arguable','likely wrong'],'ahmad_reason':['a','b','c']}).to_csv(a,index=False)
    pd.DataFrame({'instance_id':['c','a','b'],'shaheer_judgment':['likely wrong','clearly right','arguable'],'shaheer_reason':['c','a','b']}).to_csv(b,index=False)
    result=agreement_from_files(a,b,bootstrap_samples=20)
    assert result['raw_agreement']==1 and result['weighted_kappa']==1
    pd.DataFrame({'instance_id':['a','b','c'],'shaheer_judgment':['','',''],'shaheer_reason':['','','']}).to_csv(b,index=False)
    with pytest.raises(ValueError): agreement_from_files(a,b,bootstrap_samples=20)


def test_agreement_files_accept_a_named_second_judge(tmp_path):
    import pandas as pd
    from dico_nli.errors import agreement_from_files
    a=tmp_path/'a.csv'; b=tmp_path/'b.csv'
    pd.DataFrame({'instance_id':['a','b','c'],'ahmad_judgment':['clearly right','arguable','likely wrong'],'ahmad_reason':['a','b','c']}).to_csv(a,index=False)
    pd.DataFrame({'instance_id':['c','a','b'],'second_judgment':['likely wrong','arguable','arguable'],'second_reason':['c','a','b']}).to_csv(b,index=False)
    result=agreement_from_files(a,b,bootstrap_samples=20,second_judge='second')
    assert result['raw_agreement']==pytest.approx(2/3)
    assert result['second_counts']=={'arguable':2,'likely wrong':1}
    assert result['table'].tolist()==[[0,1,0],[0,1,0],[0,0,1]]
    with pytest.raises(ValueError): agreement_from_files(a,b,bootstrap_samples=20)
