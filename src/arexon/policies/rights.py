"""C02 bounded rights intake of untrusted project decision/evidence metadata.

No SPDX solver or legal opinion, and no Permission/approval/grant deserialization.
Source/Evidence exact revision edges are required by the store. Rights decisions
remain historical assertions until an independently qualified rights evaluator.
"""
from arexon.contracts.validation import ContractError,validate_record


def intake(store,cap,record,**append_scope):
    validate_record(record)
    if record['record_type'] not in ('DecisionRecord','Evidence'):
        raise ContractError('INVALID_INPUT')
    if record['record_type']=='Evidence' and (record['claim_axis']!='DECLARED' or record['status']!='NOT_RUN' or record['verification_id'] is not None):
        raise ContractError('DENIED')
    result=store.append(cap,record,**append_scope)
    return dict(result,rights_status='UNVERIFIED',grants_created=0)
