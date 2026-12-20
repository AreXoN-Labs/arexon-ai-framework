"""Finite supplied-reference comparison; no promotion to task/native qualification."""
import re
from arexon.contracts.validation import ContractError,canonical,strict_json,identity
from .matching import canonical_groups,match_required,metrics


def _need(value):
    if not value:raise ContractError()


def _ids(values,prefix):
    _need(type(values) is list and len(values)<=1000)
    _need(all(type(v) is str and re.fullmatch(prefix+r'-[0-9a-f]{32}',v) for v in values))
    _need(len(values)==len(set(values)))
    return set(values)


def selection_quality(observed,gold,*,source_bytes):
    observed=strict_json(canonical(observed));gold=strict_json(canonical(gold));source_bytes=strict_json(canonical(source_bytes))
    _need(type(observed) is dict and type(gold) is dict and set(observed)==set(gold)=={'skills','agents','sources'})
    _need(type(source_bytes) is dict)
    _ids(list(source_bytes),'src');_need(all(type(v) is int and 0<=v<=268435456 for v in source_bytes.values()))
    result={}
    for kind,prefix in (('skills','skl'),('agents','agt'),('sources','src')):
        actual=_ids(observed[kind],prefix);reference=gold[kind]
        _need(type(reference) is dict and set(reference)=={'required_groups','allowed'})
        allowed=_ids(reference['allowed'],prefix);groups=reference['required_groups']
        _need(type(groups) is list and len(groups)<=1000)
        for group in groups:
            required=_ids(group,prefix);_need(bool(required) and required<=allowed)
        normalized=canonical_groups(groups);matched=match_required(actual,normalized)
        missing=[ordinal for ordinal in range(len(normalized)) if ordinal not in matched]
        result[kind]=dict(selected=len(actual),required_groups=len(normalized),raw_required_groups=len(groups),canonical_required_groups=[sorted(g) for g in normalized],missing_groups=missing,unnecessary_ids=sorted(actual-allowed),
            metrics=metrics(len(actual),len(actual-allowed),len(matched),len(normalized)))
    excess=result['sources']['unnecessary_ids'];_need(set(observed['sources'])<=set(source_bytes))
    missing=sum(len(r['missing_groups']) for r in result.values());wrong=sum(len(result[k]['unnecessary_ids']) for k in ('skills','agents'))
    return dict(format_version='1.0',assurance='DECLARED_REFERENCE_COMPARISON_ONLY',gold_digest=identity(gold),observed_digest=identity(observed),
        groups=result,missing_required_groups=missing,false_choices=wrong,unnecessary_loaded_sources=len(excess),unnecessary_loaded_bytes=sum(source_bytes[k] for k in excess),
        quality_status='PASS' if not missing and not wrong and not excess else 'PARTIAL')
