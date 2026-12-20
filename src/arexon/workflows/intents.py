"""Bounded English intent evidence; advisory classification, never authority.

These generic purpose/technology cues are independent of benchmark task IDs and
reference answers. Unsupported language or ambiguous prose needs review.
"""
import re
from arexon.contracts.validation import ContractError

ROLES=frozenset(('implementation','testing','debugging','security','architecture','decision-recording','documentation','planning','project-management','data-analysis','research','git','requirements','performance','migration','error-handling','review','writing','execution','coordination','skills','context','llm-cost','marketing','parsing','ideation'))
DOMAINS=frozenset(('python','fastapi','django','react','frontend','node','typescript','javascript','go','java','cpp','mysql','sql','ml','pytorch','data','git','claude','superpowers','llm','marketing'))


def positive_text(text):
    # Stop at an explicit new positive clause, unlike removing an entire sentence
    # after 'without'. This remains a finite grammar, not general negation.
    return re.sub(r'\b(?:without|no|do not|don\'t|exclude|excluding)\s+.*?(?=[.;\n]|,?\s+(?:but|then|instead)\b|$)',' ',text,flags=re.I)


def clause_evidence(text):
    text=positive_text(text.lower()).replace('c++',' cpp ')
    def has(pattern):return re.search(r'\b(?:'+pattern+r')\b',text) is not None
    domains={}
    for key,pattern in dict(python='python|pytest|unittest|pydantic',fastapi='fastapi',django='django|drf',react='react|jsx|tsx|vitest|jest',frontend='frontend|browser|css|ui|accessibility',node='node|express|nextjs|next.js',go='golang|go',java='java|jvm|spring|quarkus',cpp='cpp|cxx|googletest|ctest',mysql='mysql|mariadb',sql='sql|postgres|database|queries',ml='ml|machine learning|dataset|training|model evaluation|feature engineering|train-validation',pytorch='pytorch|torch',data='data|etl|ingestion|backfill|warehouse|dataframe',git='git|github|commit|rebase|branch|pull request',claude='claude|agentshield|mcp',superpowers='superpowers',llm='llm|token|prompt|model routing',marketing='marketing|competitor|market|positioning').items():
        if has(pattern):domains[key]=2
    for child,parent in (('fastapi','python'),('django','python'),('react','frontend'),('pytorch','ml'),('mysql','sql')):
        if child in domains:domains[parent]=max(domains.get(parent,0),1)
    if has('typescript|tsc'):domains['typescript']=2
    if has('javascript'):domains['javascript']=2
    roles=set()
    if has('pytest|test|tests|testing|fixture|fixtures|coverage|regression|assertions|unittest|vitest|jest|tdd|test-first|mock|mocking'):roles.add('testing')
    strong_debug=has('debug|debugging|diagnos[a-z]*|root cause|investigat[a-z]*|reproduce|reproducing|reproduced|troubleshoot[a-z]*|unexpected|stack trace|traceback|compiler rejects')
    test_first=has('test-driven|test driven|tdd|failing-first|failing first|first a red')
    if strong_debug or (has('bug|bugs|failing|failure|crash|flaky') and not test_first):roles.add('debugging')
    if has('security|vulnerabilit[a-z]*|authentication|authorization|authn|authz|csrf|xss|ssrf|injection|credential[a-z]*|secrets|threat|sensitive|payment'):roles.add('security')
    if has('architecture|architectural|ports|adapters|hexagonal|adr|architectural decision|trade-offs|tradeoffs'):roles.add('architecture')
    if has('adr|decision record|decision records|record .* decision|capture .* choice'):roles.add('decision-recording')
    if 'decision-recording' in roles and not has('ports|adapters|hexagonal|domain boundaries|dependency inversion|design .* architecture'):roles.discard('architecture')
    if has('documentation|docs|readme|codemap|codemaps|onboarding|document navigation|user guide'):roles.add('documentation')
    if has('triage|backlog|blockers|work items|github issues|linear|project management|issue management'):roles.add('project-management')
    if has('prd|srs|acceptance criteria|requirements|specification|invariants'):roles.add('requirements')
    if has('plan|planning|ordered steps|decompose|break down|break .* into'):roles.add('planning')
    if has('ideas|brainstorm|brainstorming|explore alternatives|creative'):roles.add('ideation')
    if has('latency|throughput|performance|optimi[sz][a-z]*|speed|bottleneck|faster|slow|benchmark'):roles.add('performance')
    if has('migration|migrations|ddl|zero-downtime|expand-contract|schema change|alter table'):roles.add('migration')
    if has('circuit breaker|typed errors|error types|retry|retries|error handling|failure messages'):roles.add('error-handling')
    if has('branching|commit conventions|rebase|merge conflict|git history|cherry-pick'):roles.add('git')
    if has('research|fresh facts|current evidence|compare libraries|find existing|search .* package|technology evaluation'):roles.add('research')
    if has('data contract|data contracts|dataset|train-validation|leakage|feature preparation|data analysis|analy[sz]e .* data|machine learning'):roles.add('data-analysis')
    if has('extract|extraction|structured text|regex|parser'):roles.add('parsing')
    if has('article|blog|newsletter|long-form'):roles.add('writing')
    if has('context window|context budget'):roles.add('context')
    if has('audit .* skills|skill quality|stocktake|create .* skill|write .* skill'):roles.add('skills')
    if has('token cost|llm cost|llm spend|prompt caching|model routing'):roles.add('llm-cost')
    if has('market sizing|competitor|competitive|positioning'):roles.add('marketing')
    if has('execute .* plan|executing .* plan|implement .* plan'):roles.add('execution')
    if has('parallel|subagent|orchestrat[a-z]*|agent chain'):roles.add('coordination')
    # Distinguish an action from nouns such as 'build failure' and an object from
    # a future instruction ('tests before implementing'). Each positive clause
    # can contribute a purpose without turning every occurrence into a task.
    actions=re.findall(r'(?:^|[.;,\n]|\b(?:and|then|also|finally))\s*(?:please\s+)?(?:implement|build|create|add|write|refactor|develop)\b([^.;,\n]*)',text)
    special_object=r'\b(?:test|tests|pytest|failing.first|documentation|docs|readme|adr|decision record|plan|article|blog|requirements|specification|guide|manual|handbook|tutorial|skill|migration)\b'
    if any(not re.search(special_object,re.split(r'\b(?:with|using|before|while|including)\b',a.split(' and ')[0],maxsplit=1)[0]) for a in actions) and not roles & {'data-analysis','project-management','architecture'}:roles.add('implementation')
    if has('review|audit|inspect|code quality') and not roles:roles.add('review')
    if 'requirements' in roles:roles.discard('planning')
    if 'project-management' in roles:roles.discard('planning')
    if 'debugging' in roles and not has('pytest|tests|testing|test-first|tdd|coverage|fixture|regression test'):roles.discard('testing')
    parts=[p.strip() for p in re.split(r'[;\n]+|\b(?:then|finally|afterwards|next)\b',text) if p.strip()]
    return dict(roles=sorted(roles),domains=domains,recognized_steps=min(16,max(1,len(parts))),positive_text=text)


def evidence(text):
    positive=positive_text(text.lower()).replace('next.js','nextjs')
    parts=[re.sub(r'^(?:first|next|instead|also)[,:]?\s+','',p.strip()) for p in re.split(r'[.;\n]+|\b(?:then|finally|afterwards)\b|\band\s+(?=(?:implement|build|create|add|write|refactor|develop|test|review|audit|use|design|record|plan)\b)',positive) if p.strip()]
    if len(parts)>64:raise ContractError('INCOMPLETE')
    clauses=[clause_evidence(p) for p in parts]
    parents=dict(fastapi='python',django='python',react='frontend',pytorch='ml',mysql='sql',typescript='javascript')
    technology={'python','fastapi','django','react','frontend','node','typescript','javascript','go','java','cpp','ml','pytorch','mysql','sql'}
    def lineage(root):
        result=[root]
        while root in parents:root=parents[root];result.append(root)
        return result
    def clusters(domains):
        tech=set(domains)&technology
        roots=sorted(d for d in tech if not any(d in lineage(other)[1:] for other in tech))
        qualifiers=tech&{'typescript','javascript'} if 'react' in tech else set()
        roots=[d for d in roots if d not in qualifiers]
        result=[]
        for root in roots:
            scope={d:v for d,v in domains.items() if d not in technology}
            scope.update({d:3 if d==root else 1 for d in lineage(root)})
            if root=='react':scope.update({ancestor:1 for d in qualifiers for ancestor in lineage(d)})
            result.append((root,scope))
        return result
    ambient={};strong={}
    for clause in clauses:
        for root,scope in clusters(clause['domains']):
            previous=ambient.setdefault(root,{})
            for d,value in scope.items():previous[d]=max(value,previous.get(d,0))
            strong[root]=strong.get(root,False) or bool(set(clause['roles'])-{'testing'})
    # A generic language mention in a test request is not a separate project
    # stack when a positive child framework is known. An explicit independent
    # implementation in that language still remains its own stack.
    for root in list(ambient):
        if not strong[root] and any(other!=root and ambient[other].get(root)==1 for other in ambient):ambient.pop(root)
    obligations=[];seen=set()
    for ordinal,clause in enumerate(clauses):
        own=clusters(clause['domains']);inherited=False
        if not own:
            contexts=sorted(ambient.items()) if ambient else [(None,clause['domains'])]
            inherited=bool(ambient)
        else:
            contexts=[]
            for root,scope in own:
                children=[(r,d) for r,d in sorted(ambient.items()) if r!=root and d.get(root)==1]
                if children and 'implementation' not in clause['roles']:
                    contexts.extend(children);inherited=True
                    if root in ambient and strong[root]:contexts.append((root,ambient[root]))
                else:contexts.append((root,scope))
        for root,context in contexts:
            domains={**{d:v for d,v in clause['domains'].items() if d not in technology},**context}
            for role in clause['roles']:
                pin=(role,tuple(sorted(domains.items())))
                if pin in seen:continue
                seen.add(pin);obligations.append(dict(role=role,domains=domains,text=clause['positive_text'],clause=ordinal,inherited_context=inherited,ambiguous_context=inherited and len(contexts)>1))
    return dict(roles=sorted({r for c in clauses for r in c['roles']}),domains={k:max(c['domains'].get(k,0) for c in clauses) for k in {d for c in clauses for d in c['domains']}},
        recognized_steps=max(1,len(clauses)),positive_text=positive,obligations=obligations)
