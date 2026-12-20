"""Preregistered criterion-aware reference projection and bounded 1:1 matching."""
from collections import deque
from decimal import Decimal
from arexon.contracts.validation import ContractError


def canonical_groups(groups):
    unique={tuple(sorted(group)):frozenset(group) for group in groups}
    values=sorted(unique.values(),key=lambda g:(len(g),tuple(sorted(g))))
    # Flat required clauses are conjunctions of alternatives: A subset B means
    # A AND B == A. This removes a derived dependency duplicating an alternative
    # obligation; it never removes an independent required ID.
    result=[]
    for group in values:
        if not any(previous<=group for previous in result):result.append(group)
    return result


def match_required(actual,groups):
    matched_id={};matched_group={};work=0
    for start in range(len(groups)):
        queue=deque([start]);seen={start};previous={};free=None
        while queue and free is None:
            index=queue.popleft()
            for key in sorted(groups[index]&actual):
                work+=1
                if work>2000000:raise ContractError('INCOMPLETE')
                if key in previous:continue
                previous[key]=index
                if key not in matched_id:free=key;break
                other=matched_id[key]
                if other not in seen:seen.add(other);queue.append(other)
        while free is not None:
            index=previous[free];old=matched_group.get(index)
            matched_group[index]=free;matched_id[free]=index;free=old
    return matched_group


def metrics(selected,disallowed,matched,required):
    correct=selected-disallowed
    precision=(correct,selected) if selected else (int(required==0),1)
    recall=(matched,required) if required else (1,1)
    p,pd=precision;r,rd=recall
    harmonic=(2*p*r,p*rd+r*pd) if p*rd+r*pd else (0,1)
    strict=(matched,selected) if selected else (int(required==0),1)
    strict_f1=(2*matched,selected+required) if selected+required else (1,1)
    def ratio(pair):
        n,d=pair
        return dict(numerator=n,denominator=d,value=format(Decimal(n)/Decimal(d),'.12f'))
    return dict(correct_allowed_ids=correct,selected_ids=selected,matched_required_groups=matched,required_groups=required,
        precision_allowed=ratio(precision),recall_required_groups=ratio(recall),mixed_f1=ratio(harmonic),strict_required_precision=ratio(strict),strict_required_f1=ratio(strict_f1),
        definition='Allowed-ID precision, canonical required-clause 1:1 recall, mixed harmonic F1. Strict required-only scores shown separately; not task success.')
