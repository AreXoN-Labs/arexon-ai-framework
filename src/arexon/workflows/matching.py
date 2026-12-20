"""Deterministic English lexical retrieval over inert metadata, not competence."""
from collections import Counter
import math
import re
from functools import lru_cache
from types import CodeType
from arexon.contracts.validation import ContractError,canonical,strict_json,identity
from arexon.extensions.metadata import _validated_catalog,_bundle_from_validated
from arexon.workflows import intents as _intents

SELECTOR_VERSION='intent-coverage-2.1'


def selection_identity():
    functions=(_terms,_intents.positive_text,_intents.clause_evidence,_intents.evidence,MetadataMatcher.__init__,MetadataMatcher._rank,MetadataMatcher._fallback,MetadataMatcher._cover,MetadataMatcher._cover_agents,MetadataMatcher.recommend,_bundle_from_validated)
    return _engine_pin(SELECTOR_VERSION,tuple(f.__code__ for f in functions),tuple(sorted(_WORDS.items())),tuple(sorted(_intents.ROLES)),tuple(sorted(_intents.DOMAINS)),tuple(sorted(_STOP)))


def _code_data(value):
    if isinstance(value,CodeType):return dict(bytecode=value.co_code.hex(),constants=[_code_data(c) for c in value.co_consts],names=list(value.co_names))
    if isinstance(value,(tuple,frozenset)):return dict(kind=type(value).__name__,values=sorted((_code_data(v) for v in value),key=repr) if isinstance(value,frozenset) else [_code_data(v) for v in value])
    if value is None or type(value) in (str,int,bool):return value
    return dict(kind=type(value).__name__,value=repr(value))


@lru_cache(maxsize=8)
def _engine_pin(version,codes,words,roles,domains,stop):
    # No filesystem/path/line-number lookup; immutable code objects and policy
    # values key this bounded derived cache. Replacing code invalidates it.
    return identity(dict(algorithm=version,code=[_code_data(c) for c in codes],normalization=[list(w) for w in words],roles=list(roles),domains=list(domains),stop=list(stop)))

_STOP=frozenset('a an the and or to of for in on with from as is are be by this that when use using expert specialist proactively ecc sp'.split())
_WORDS=dict(tests='test',testing='test',tested='test',bugs='bug',debugging='debug',docs='documentation',documenting='documentation',documents='document',architectural='architecture',planning='plan',pipelines='pipeline',pythonic='python',typed='type',typing='type',types='type',reviewer='review',reviewing='review',reviews='review',errors='error',fixtures='fixture',dependencies='dependency',schemas='schema',patterns='pattern')
_WORDS.update(plans='plan',steps='step',features='feature',requests='request',inputs='input',handlers='handler',records='record',boundaries='boundary',decisions='decision',alternatives='alternative',consequences='consequence',services='service',modules='module',contracts='contract',systems='system',writing='write',implementation='implement',implementing='implement',diagnose='debug',diagnosing='debug',investigate='debug',bug='debug',bugs='debug',failure='error',failures='error',fails='error',failing='error',codemap='documentation',codemaps='documentation',readme='documentation',doc='documentation')


def _need(value,code='INVALID_INPUT'):
    if not value:raise ContractError(code)


def _terms(text):return [_WORDS.get(t,t) for t in re.findall(r'[a-z0-9]+',text.lower()) if t not in _STOP]


class MetadataMatcher:
    """An owned validated catalog snapshot; no FILE/current-grant observation.

    Legacy lexical roots obey root limits before dependency closure. Profile2
    covers explicit purposes/mandatory roots before the optional root budget.
    Text is an untrusted
    query, never executable configuration. Results identify candidate guidance,
    not observed semantic task success, native authority or agent execution.
    """
    def __init__(self,catalog,*,contracts,project_id,applicability=None):
        self._catalog,_=_validated_catalog(catalog,contracts=contracts,project_id=project_id)
        for group in self._catalog.values():group.sort(key=lambda r:r['record_id'])
        self._project=project_id;self._digest=identity(self._catalog);self._indexes={}
        profile=dict(format_version='1.0',rules=[]) if applicability is None else strict_json(canonical(applicability))
        _need(type(profile) is dict)
        semantic=profile.get('format_version') in ('2.0','2.1')
        _need((set(profile)=={'format_version','rules','capabilities'} if semantic else set(profile)=={'format_version','rules'} and profile.get('format_version')=='1.0'))
        _need(type(profile['rules']) is list and len(profile['rules'])<=1000)
        records={r['record_id']:r for kind in ('skills','agents') for r in self._catalog[kind]};self._scope={}
        for rule in profile['rules']:
            _need(type(rule) is dict and set(rule)=={'record_id','metadata_digest','any_groups'})
            key=rule['record_id'];_need(type(key) is str and key in records,'INCOMPLETE');_need(key not in self._scope,'CONFLICT')
            _need(rule['metadata_digest']==identity(records[key]),'DRIFT')
            _need(type(rule['any_groups']) is list and 1<=len(rule['any_groups'])<=16)
            groups=[]
            for words in rule['any_groups']:
                _need(type(words) is list and 1<=len(words)<=32 and all(type(w) is str and re.fullmatch(r'[a-z][a-z0-9-]{0,63}',w) for w in words))
                groups.append(frozenset(t for w in words for t in _terms(w)))
                _need(bool(groups[-1]))
            self._scope[key]=groups
        self._profile_digest=identity(profile)
        self._capabilities=None
        if semantic:
            self._capabilities={};_need(type(profile['capabilities']) is list and len(profile['capabilities'])<=1000)
            for cap in profile['capabilities']:
                base={'record_id','metadata_digest','roles','domains'}
                _need(type(cap) is dict and base<=set(cap)<=base|({'index_text','primary_roles'} if profile['format_version']=='2.1' else set()))
                key=cap['record_id'];_need(type(key) is str and key in records,'INCOMPLETE');_need(key not in self._capabilities,'CONFLICT')
                _need(cap['metadata_digest']==identity(records[key]),'DRIFT')
                for field,allowed in (('roles',_intents.ROLES),('domains',_intents.DOMAINS)):
                    _need(type(cap[field]) is list and len(cap[field])<=32 and all(type(v) is str and v in allowed for v in cap[field]))
                    _need(len(cap[field])==len(set(cap[field])),'CONFLICT')
                _need(bool(cap['roles']));self._capabilities[key]=cap
                if 'index_text' in cap:_need(type(cap['index_text']) is str and 1<=len(cap['index_text'])<=4096)
                if 'primary_roles' in cap:_need(type(cap['primary_roles']) is list and all(type(r) is str and r in cap['roles'] for r in cap['primary_roles']) and len(cap['primary_roles'])==len(set(cap['primary_roles'])))
        for kind,field in (('skills','description'),('agents','role')):
            docs={r['record_id']:Counter(_terms(r['name'])*3+_terms((self._capabilities or {}).get(r['record_id'],{}).get('index_text',r[field]))) for r in self._catalog[kind] if kind!='skills' or r['activation']!='DISABLED'}
            df=Counter(t for terms in docs.values() for t in terms);average=sum(map(lambda d:sum(d.values()),docs.values()))/max(1,len(docs))
            self._indexes[kind]=(docs,df,max(1,average))

    def __reduce__(self):raise TypeError('Rebuild metadata matching from supplied catalog data')

    def _rank(self,kind,text,limit):
        # Narrow English clause handling, not general negation understanding.
        text=_intents.positive_text(text)
        docs,df,average=self._indexes[kind];query=set(_terms(text));ranked=[]
        for key,terms in docs.items():
            if any(not query.intersection(group) for group in self._scope.get(key,())):continue
            length=sum(terms.values());score=0.0
            for term in sorted(query.intersection(terms)):
                frequency=terms[term];idf=math.log(1+(len(docs)-df[term]+0.5)/(df[term]+0.5))
                score+=idf*frequency*2.2/(frequency+1.2*(0.25+0.75*length/average))
            value=round(score*1000000)
            if value>0:ranked.append((value,key))
        ranked.sort(key=lambda x:(-x[0],x[1]))
        # Term overlap is not proof that one skill satisfies another requirement.
        # Keep distinct eligible candidates; only very weak advisory matches are
        # omitted. Exact Source/body deduplication belongs to the reader layer.
        if not ranked:return []
        floor=ranked[0][0]*35//100
        return [dict(record_id=key,lexical_score=score) for score,key in ranked[:limit] if score>=floor]

    def _fallback(self,kind,text):
        ranked=self._rank(kind,text,1000)
        if not ranked:return []
        return [r for r in ranked[:2] if r['lexical_score']*10>=ranked[0]['lexical_score']*9]

    def _cover(self,stage):
        facts=_intents.evidence(stage['text']);chosen={};coverage=[];unresolved=[]
        # A separate obligation per positive purpose. A strong implementation
        # hit cannot consume the testing/planning obligation's retrieval slot.
        for obligation in facts['obligations']:
            role=obligation['role'];domains=obligation['domains']
            lexical={r['record_id']:r['lexical_score'] for r in self._rank('skills',obligation['text'],1000)}
            query=set(_terms(obligation['text']))|set(domains)
            candidates=[]
            for key,cap in self._capabilities.items():
                if key not in self._indexes['skills'][0] or role not in cap['roles']:continue
                if any(not query.intersection(group) for group in self._scope.get(key,())):continue
                if cap['domains'] and not any(d in domains for d in cap['domains']):continue
                specificity=max((domains.get(d,0) for d in cap['domains']),default=0)
                candidates.append((specificity,lexical.get(key,0),key))
            candidates.sort(key=lambda c:(-c[0],-c[1],c[2]))
            if not candidates:
                unresolved.append(role)
                for row in self._fallback('skills',obligation['text']+' '+' '.join(domains)):chosen[row['record_id']]=row
                continue
            top=candidates[0];ties=[c for c in candidates if c[0]==top[0] and (c[1]==top[1] or top[1]>0 and c[1]*10>=top[1]*9)]
            # Bound uncertain expansion; preserve ambiguity instead of declaring
            # calibrated confidence or silently dropping a required purpose.
            selected=ties[:2] if len(ties)>1 else [top]
            if len(ties)>2 or obligation['ambiguous_context']:unresolved.append(role)
            for specificity,score,key in selected:chosen[key]=dict(record_id=key,lexical_score=score)
            coverage.append(dict(role=role,domains=sorted(domains),clause=obligation['clause'],skill_ids=[c[2] for c in selected],evidence='AMBIGUOUS' if len(ties)>1 or obligation['ambiguous_context'] else 'EXPLICIT_PURPOSE_AND_DOMAIN' if top[0] else 'EXPLICIT_PURPOSE',calibrated_probability=None))
        if not facts['roles']:
            for row in self._fallback('skills',stage['text']):chosen[row['record_id']]=row
            unresolved.append('UNCLASSIFIED_PURPOSE')
        return list(chosen.values()),dict(intent_facets=facts['roles'],recognized_steps=facts['recognized_steps'],coverage=coverage,unresolved_facets=unresolved,
            selection_status='REVIEW_REQUIRED' if unresolved or any(c['evidence']=='AMBIGUOUS' for c in coverage) else 'COVERED_DECLARED_PURPOSES',confidence_scope='Finite rule evidence; not calibrated semantic correctness',root_budget_exceeded=len(chosen)>stage['skill_limit'])

    def _cover_agents(self,stage):
        facts=_intents.evidence(stage['text']);units=facts['obligations'];candidates={};unresolved=[]
        for i,unit in enumerate(units):
            query=set(_terms(unit['text']))|set(unit['domains'])
            scores={r['record_id']:r['lexical_score'] for r in self._rank('agents',unit['text']+' '+' '.join(unit['domains']),1000)}
            found=False
            for key,cap in self._capabilities.items():
                if key not in self._indexes['agents'][0] or unit['role'] not in cap['roles']:continue
                if any(not query.intersection(group) for group in self._scope.get(key,())):continue
                if cap['domains'] and not any(d in unit['domains'] for d in cap['domains']):continue
                found=True
                primary=int(unit['role'] in cap.get('primary_roles',cap['roles']))
                specific=max((unit['domains'].get(d,0) for d in cap['domains']),default=0)
                candidates.setdefault(key,{})[i]=(primary,specific,scores.get(key,0))
            specialist={'security','performance','architecture','decision-recording','planning','requirements','project-management','documentation'}
            if unit['role'] in specialist and any(matches.get(i,(0,))[0] for matches in candidates.values()):
                # Incidental broad-role coverage cannot discharge a requested
                # specialist purpose when an eligible primary adviser exists.
                for matches in candidates.values():
                    if i in matches and not matches[i][0]:del matches[i]
            if not found:unresolved.append(unit['role'])
        uncovered=set(range(len(units)));chosen={};coverage=[]
        while uncovered:
            ranked=[]
            for key,matches in candidates.items():
                useful=sorted(set(matches)&uncovered)
                if useful:ranked.append((len(useful),sum(matches[i][0] for i in useful),sum(matches[i][1] for i in useful),sum(matches[i][2] for i in useful),key,useful))
            if not ranked:break
            ranked.sort(key=lambda r:(-r[0],-r[1],-r[2],-r[3],r[4]));best=ranked[0]
            ties=[r for r in ranked if r[:4]==best[:4]][:2]
            for _,_,_,score,key,useful in ties:
                chosen[key]=dict(record_id=key,lexical_score=score);uncovered.difference_update(useful)
                coverage.append(dict(agent_id=key,obligations=useful,evidence='AMBIGUOUS' if len(ties)>1 else 'DECLARED_PURPOSE_COVERAGE',calibrated_probability=None))
        for i in sorted(uncovered):
            unit=units[i]
            for row in self._fallback('agents',unit['text']+' '+' '.join(unit['domains'])):chosen[row['record_id']]=row
        if not units:
            unresolved.append('UNCLASSIFIED_PURPOSE')
            for row in self._fallback('agents',stage['text']):chosen[row['record_id']]=row
        return list(chosen.values()),dict(coverage=coverage,unresolved_facets=sorted(set(unresolved)),selection_status='REVIEW_REQUIRED' if unresolved or uncovered or any(c['evidence']=='AMBIGUOUS' for c in coverage) else 'COVERED_DECLARED_PURPOSES')

    def recommend(self,intent):
        intent=strict_json(canonical(intent));_need(type(intent) is dict and set(intent)=={'format_version','stages'})
        _need(intent['format_version']=='1.0','UNSUPPORTED');_need(type(intent['stages']) is list and 1<=len(intent['stages'])<=16)
        stages=[];seen=set();roots=set();agents=set();mandatory_sources=set()
        for stage in intent['stages']:
            base={'stage_id','text','skill_limit','agent_limit'}
            _need(type(stage) is dict and base<=set(stage)<=base|{'required_skill_ids','required_agent_ids','required_source_ids'})
            key=stage['stage_id'];_need(type(key) is str and re.fullmatch(r'[a-z][a-z0-9-]{0,63}',key) is not None)
            _need(key not in seen,'CONFLICT');seen.add(key)
            _need(type(stage['text']) is str and 1<=len(stage['text'])<=4096)
            _need(type(stage['skill_limit']) is int and 1<=stage['skill_limit']<=8)
            _need(type(stage['agent_limit']) is int and 0<=stage['agent_limit']<=4)
            skills,diagnostics=self._cover(stage) if self._capabilities is not None else (self._rank('skills',stage['text'],stage['skill_limit']),{})
            annotated_agents=self._capabilities is not None and any(key in self._indexes['agents'][0] for key in self._capabilities)
            if stage['agent_limit'] and annotated_agents:
                roles,agent_info=self._cover_agents(stage)
                diagnostics['agent_coverage']=agent_info['coverage'];diagnostics['agent_unresolved_facets']=agent_info['unresolved_facets']
                if agent_info['selection_status']=='REVIEW_REQUIRED':diagnostics['selection_status']='REVIEW_REQUIRED'
            else:roles=self._rank('agents',stage['text'],stage['agent_limit'])
            for field,kind,prefix,target in (('required_skill_ids','skills','skl',skills),('required_agent_ids','agents','agt',roles),('required_source_ids','sources','src',None)):
                values=stage.get(field,[]);_need(type(values) is list and len(values)<=32 and all(type(k) is str and re.fullmatch(prefix+r'-[0-9a-f]{32}',k) for k in values))
                _need(len(values)==len(set(values)),'CONFLICT');_need(set(values)<={r['record_id'] for r in self._catalog[kind]},'INCOMPLETE')
                if target is None:mandatory_sources.update(values)
                else:
                    for value in values:
                        if value not in {r['record_id'] for r in target}:target.append(dict(record_id=value,lexical_score=0))
            _need(len(skills)<=32 and len(roles)<=32,'INCOMPLETE')
            _need(bool(skills) and (bool(roles) or stage['agent_limit']==0),'INCOMPLETE')
            skill_ids=[r['record_id'] for r in skills];agent_ids=[r['record_id'] for r in roles]
            bundle=_bundle_from_validated(self._catalog,project_id=self._project,skill_ids=skill_ids,agent_ids=agent_ids)
            stages.append(dict(stage_id=key,root_skill_ids=skill_ids,agent_ids=agent_ids,ranked_skills=skills,ranked_agents=roles,bundle=bundle,mandatory_source_ids=stage.get('required_source_ids',[]),**diagnostics))
            roots.update(skill_ids);agents.update(agent_ids)
        bundle=_bundle_from_validated(self._catalog,project_id=self._project,skill_ids=sorted(roots),agent_ids=sorted(agents))
        _need('metadata.read' in bundle['requested_actions'],'INCOMPLETE')
        requirements=dict(format_version='2.0',skill_ids=sorted(roots),agent_ids=sorted(agents),actions=['metadata.read'])
        result=dict(format_version='1.0',selector_identity=selection_identity(),catalog_digest=self._digest,applicability_digest=self._profile_digest,intent_digest=identity(intent),requirements=requirements,stages=stages,bundle=bundle,mandatory_source_ids=sorted(mandatory_sources),
            basis='Versioned bounded English purpose coverage and domain evidence with controlled ambiguous expansion; lexical fallback is advisory. Explicit obligations/dependency closure precede optional root budget; no competence probability',authority='NOT_ADMITTED',competence='NOT_OBSERVED')

        return strict_json(canonical(result))
