"""Task-scoped inert rule selection. Host permissions always remain independent.

Only explicit supplied path/dependency metadata is inspected; nothing is scanned,
imported, executed or fetched. Lexical routing is a reproducible applicability
contract, not semantic comprehension. A current host model may add candidates.
Unknown language/technology retains conditional mandatory guidance conservatively.
"""
import hashlib
import re
from copy import deepcopy
from pathlib import PurePosixPath

from arexon.contracts.validation import canonical, identity, strict_json
from arexon.extensions.catalog import GuidanceCatalog, task_digest
from arexon.performance import PerformanceMonitor

VERSION = 'task-rules-v1'
_LEVELS = {'MANDATORY': 0, 'RECOMMENDED': 1, 'OPTIONAL': 2}
_FIELDS = {'id','level','priority','languages','technologies','intents','requires','conflicts','source'}
_TAG = re.compile(r'[a-z][a-z0-9-]{0,47}\Z')
_SUFFIXES = {'.py':'python','.pyi':'python','.js':'javascript','.jsx':'javascript',
    '.mjs':'javascript','.cjs':'javascript','.ts':'typescript','.tsx':'typescript',
    '.go':'go','.rs':'rust','.java':'java','.kt':'kotlin','.swift':'swift','.c':'c',
    '.cpp':'cpp','.cc':'cpp','.cxx':'cpp','.cs':'csharp','.rb':'ruby','.php':'php',
    '.sql':'sql','.html':'html','.css':'css','.sh':'shell'}
_FILENAMES = {'pyproject.toml':('python',None),'Cargo.toml':('rust',None),
    'go.mod':('go',None),'package.json':(None,'node'),'Dockerfile':(None,'docker'),
    'pom.xml':('java',None),'Gemfile':('ruby',None)}
_DEPENDENCIES = {'react':'react','vue':'vue','svelte':'svelte','@angular/core':'angular',
    'next':'nextjs','fastapi':'fastapi','django':'django','flask':'flask',
    'pg':'postgres','psycopg':'postgres','sqlite3':'sqlite','better-sqlite3':'sqlite',
    'mysql2':'mysql','typescript':'typescript'}
_CUES = {
    'code':('code','implement','function','programming','kod','implementacja'),
    'architecture':('architecture','architectural','design','architektura'),
    'test':('test','tests','testing','pytest','unittest','testy'),
    'security':('security','secure','authentication','authorization','vulnerability','secrets'),
    'performance':('performance','latency','memory','optimize','profiling','wydajność'),
    'documentation':('documentation','docs','readme','document','dokumentacja'),
    'database':('database','query','sql','schema','migration','sqlite','postgres'),
    'frontend':('frontend','css','react','ui','accessibility','browser'),
    'backend':('backend','server','service','fastapi','django'),
    'api':('api','endpoint','http','rest','graphql'),
    'devops':('devops','deployment','ci','container','docker','kubernetes'),
    'agents':('agent','agents','delegation','coordination'),
    'review':('review','audit','recenzja','audyt'),
    'refactor':('refactor','refactoring'),
    'bugfix':('bug','bugfix','repair','fix','debug','błąd'),
}
_LANGUAGES = set(_SUFFIXES.values())
_TECHNOLOGIES = set(_DEPENDENCIES.values()) | {'spring','dotnet','docker','kubernetes','terraform','github-actions','node'}


def _need(value):
    if not value:
        raise ValueError('Invalid or incomplete rule inputs')


def _tags(values, maximum=64):
    return type(values) is list and len(values) <= maximum and all(type(v) is str and _TAG.fullmatch(v) for v in values) and len(values) == len(set(values))


def detect_technologies(task, *, paths=(), manifests=None, technologies=()):
    """Classify approved relative path names and supplied inert package metadata.

    This is no discovery permission. The caller must acquire bytes under its own
    existing FILE ceiling. No glob scan, symlink traversal, code or install hooks.
    Empty language/technology sets mean UNKNOWN, not proof of absence. Conditions
    using task intents mean exact documented lexical cues, not inferred intent.
    """
    task_digest(task)
    _need(type(paths) in (tuple,list) and len(paths) <= 2048)
    _need(type(technologies) in (tuple,list) and len(technologies) <= 64 and all(type(v) is str and v in _TECHNOLOGIES for v in technologies))
    manifests = {} if manifests is None else manifests
    _need(type(manifests) is dict and len(manifests) <= 16)
    _need(all(type(v) is bytes and len(v) <= 65536 for v in manifests.values()) and sum(map(len,manifests.values())) <= 262144)
    languages=set();tech=set(technologies)
    def path_facts(path):
        _need(type(path) is str and 0 < len(path) <= 1024 and '\\' not in path)
        pieces=path.split('/')
        _need(all(p and p not in ('.','..') and ':' not in p and not any(ord(c)<32 for c in p) for p in pieces))
        value=PurePosixPath(path)
        if value.suffix in _SUFFIXES:languages.add(_SUFFIXES[value.suffix])
        lang,technology=_FILENAMES.get(value.name,(None,None))
        if lang:languages.add(lang)
        if technology:tech.add(technology)
        if value.suffix == '.tf':tech.add('terraform')
        if path.startswith('.github/workflows/') and value.suffix in ('.yml','.yaml'):tech.add('github-actions')
        if value.suffix in ('.csproj','.sln'):languages.add('csharp');tech.add('dotnet')
        return value.name
    for path in paths:path_facts(path)
    for path,raw in manifests.items():
        name=path_facts(path)
        _need(name in ('package.json','pyproject.toml'))
        try:
            if name == 'package.json':
                value=strict_json(raw)
                _need(type(value) is dict)
                dependencies=[]
                for key in ('dependencies','devDependencies','peerDependencies','optionalDependencies'):
                    group=value.get(key,{})
                    _need(type(group) is dict and len(group) <= 1024)
                    dependencies.extend(group)
            else:
                import tomllib
                value=tomllib.loads(raw.decode('utf-8',errors='strict'))
                project=value.get('project',{})
                _need(type(project) is dict)
                dependencies=project.get('dependencies',[])
                _need(type(dependencies) is list and len(dependencies) <= 1024 and all(type(v) is str for v in dependencies))
                dependencies=[re.split(r'[\[<>=!~;\s]',v,1)[0].lower() for v in dependencies]
            for key in dependencies:
                if key in _DEPENDENCIES:tech.add(_DEPENDENCIES[key])
        except (ValueError,TypeError,UnicodeError,RecursionError):
            raise ValueError('Invalid bounded dependency metadata') from None
    words=set(re.findall(r'[\w+#-]+',task.casefold()))
    for language in _LANGUAGES:
        if language in words:languages.add(language)
    if 'c++' in task.casefold():languages.add('cpp')
    if 'c#' in task.casefold():languages.add('csharp')
    tech.update(words & _TECHNOLOGIES)
    intents={key for key,values in _CUES.items() if words.intersection(values)}
    if intents & {'bugfix','refactor'}:intents.add('code')
    intents=sorted(intents)
    return dict(languages=sorted(languages),technologies=sorted(tech),intents=intents,
                source='SUPPLIED_PATHS_DEPENDENCIES_AND_LEXICAL_TASK',
                inputs_digest=identity(dict(paths=sorted(paths),manifests={key:'sha256:'+hashlib.sha256(raw).hexdigest() for key,raw in manifests.items()},technologies=sorted(technologies))),
                unknown_dimensions=[key for key,values in (('languages',languages),('technologies',tech)) if not values],
                semantic_completeness='NOT_QUALIFIED')


class RuleSelectionError(ValueError):
    def __init__(self,status,**details):
        self.diagnostics=dict(status=status,**details)
        super().__init__('Rule selection '+status)


class RuleManager:
    """Immutable policy + transitive catalog closure + freshly checked RAM cache.

    Source labels identify guidance provenance; they grant no precedence over host
    instructions. Conflicts block selection rather than silently discarding rules.
    Priorities order compatible guidance only. Custom USER/PROJECT definitions use
    the same validated catalog contract and cannot override IDs or permissions.
    """
    def __init__(self,catalog,policy,reader,*,monitor=None):
        _need(type(catalog) is GuidanceCatalog and callable(reader))
        value=strict_json(canonical(policy))
        _need(type(value) is dict and set(value) == {'format_version','rules'} and value['format_version'] == '1.0')
        _need(type(value['rules']) is list and 1 <= len(value['rules']) <= 512)
        rows={row['id']:row for row in catalog.rows()};definitions={}
        for rule in value['rules']:
            _need(type(rule) is dict and set(rule) == _FIELDS)
            key=rule['id']
            _need(type(key) is str and key.startswith('rule-') and key in rows and rows[key]['kind'] == 'SKILL' and key not in definitions)
            _need(type(rule['level']) is str and rule['level'] in _LEVELS and type(rule['priority']) is int and 0 <= rule['priority'] <= 1000)
            _need(type(rule['source']) is str and rule['source'] in ('BUNDLED','USER','PROJECT'))
            _need(all(_tags(rule[field]) for field in ('languages','technologies','intents')))
            _need(all(type(rule[field]) is list and len(rule[field]) <= 512 and all(type(k) is str and k in rows for k in rule[field]) and len(rule[field]) == len(set(rule[field])) for field in ('requires','conflicts')))
            _need(set(rule['intents']) <= set(_CUES))
            _need(set(rule['languages']) <= _LANGUAGES and set(rule['technologies']) <= _TECHNOLOGIES)
            _need(key not in rule['conflicts'])
            definitions[key]=rule
        dependencies_changed = False
        for key, rule in definitions.items():
            _need(set(rule['requires']) <= set(definitions) and set(rule['conflicts']) <= set(definitions))
            requires = sorted(set(rows[key]['requires']) | set(rule['requires']))
            if requires != rows[key]['requires']:
                rows[key]['requires'] = requires
                dependencies_changed = True
        if dependencies_changed:
            # Added edges need the same graph and payload checks as any new catalog.
            GuidanceCatalog(list(rows.values()), project=catalog.digest)
        else:
            catalog._validate_project_binding(catalog.digest)
        self._rows=rows;self._rules=definitions;self._reader=reader
        self.digest=identity(dict(version=VERSION,catalog=catalog.digest,policy=value))
        self._cache={};self._hits=self._misses=self._rejected=0
        self._monitor=PerformanceMonitor() if monitor is None else monitor
        _need(type(self._monitor) is PerformanceMonitor)

    def _order(self,key):
        rule=self._rules.get(key,{})
        return (_LEVELS.get(rule.get('level'),3),-rule.get('priority',0),key)

    def _applicable(self,rule,facts):
        unknown=False
        for dimension in ('languages','technologies','intents'):
            wanted=set(rule[dimension]);actual=set(facts[dimension])
            if not wanted:continue
            if wanted & actual:continue
            if dimension in facts['unknown_dimensions']:
                unknown=True;continue
            return False,False
        return True,unknown

    def select(self,task,*,paths=(),manifests=None,technologies=(),candidates=(),optional=(),max_bytes=262144,max_recommended=12,max_entries=128):
        """No required guidance is trimmed for context size; overflow is INCOMPLETE.

        RECOMMENDED rules follow applicability or explicit host-model candidates.
        OPTIONAL rules need an explicit optional choice. Candidate IDs never remove
        mandatory guidance. All returned bodies remain NOT_DELIVERED until read by
        the client through the existing instruction delivery protocol.
        """
        def operation():
            facts=detect_technologies(task,paths=paths,manifests=manifests,technologies=technologies)
            _need(type(max_bytes) is int and 1 <= max_bytes <= 4194304)
            _need(type(max_entries) is int and 1 <= max_entries <= 128)
            _need(type(max_recommended) is int and 0 <= max_recommended <= 128)
            for values in (candidates,optional):
                _need(type(values) in (tuple,list) and len(values) <= 512 and all(type(k) is str and k in self._rules for k in values) and len(set(values)) == len(values))
            cache_key=identity(dict(policy=self.digest,task=task_digest(task),facts=facts,candidates=sorted(candidates),optional=sorted(optional),max_bytes=max_bytes,max_recommended=max_recommended,max_entries=max_entries))
            if cache_key in self._cache:
                result=deepcopy(self._cache[cache_key]);self._verify(result['selected_ids'],max_bytes)
                self._hits+=1;self._monitor.cache('HIT');result['cache']='HIT';return result
            self._misses+=1;self._monitor.cache('MISS')
            mandatory={k for k,r in self._rules.items() if r['level']=='MANDATORY' and self._applicable(r,facts)[0]}
            # Existing host catalog mandatory rows are always retained too.
            mandatory.update(k for k,r in self._rows.items() if r['mandatory'])
            roots=set(mandatory)|set(candidates)|set(optional)
            recommended=sorted((k for k,r in self._rules.items() if r['level']=='RECOMMENDED' and self._applicable(r,facts)==(True,False)),key=self._order)
            roots.update(recommended[:max_recommended])
            pending=list(roots);selected=set(roots)
            while pending:
                for dep in self._rows[pending.pop()]['requires']:
                    if dep not in selected:selected.add(dep);pending.append(dep)
            if len(selected)>max_entries:raise RuleSelectionError('INCOMPLETE',reason='Selected guidance count exceeds delivery ceiling',required_ids=sorted(mandatory))
            conflicts=sorted({tuple(sorted((key,other))) for key in selected if key in self._rules for other in self._rules[key]['conflicts'] if other in selected})
            if conflicts:raise RuleSelectionError('CONFLICT',pairs=[list(pair) for pair in conflicts],required_ids=sorted(mandatory))
            bodies=self._verify(sorted(selected),max_bytes)
            by_digest={};aliases={}
            for key in sorted(selected,key=self._order):
                pin=(self._rows[key]['kind'],self._rows[key]['digest'],key if self._rows[key]['kind']=='AGENT' else None);aliases[key]=by_digest.setdefault(pin,key)
            entries=[]
            for key in sorted(set(aliases.values()),key=self._order):
                row=deepcopy(self._rows[key]);members=[member for member,target in aliases.items() if target==key]
                row['mandatory']=any(member in mandatory for member in members)
                row['requires']=sorted({aliases[dep] for member in members for dep in self._rows[member]['requires'] if aliases[dep]!=key})
                entries.append(row)
            try:GuidanceCatalog(entries,project=self.digest) if entries else None
            except ValueError:raise RuleSelectionError('CONFLICT',reason='Exact content aliases form a contradictory dependency order') from None
            # Preserve precedence among ready instructions. A dependent body must
            # never be delivered before the prerequisite it refers to.
            ordered=[];emitted=set()
            while entries:
                index=next(i for i,row in enumerate(entries) if emitted.issuperset(row['requires']))
                row=entries.pop(index);ordered.append(row);emitted.add(row['id'])
            entries=ordered
            delivery=[row['id'] for row in entries]
            if sum(len(bodies[k]) for k in delivery)>max_bytes:raise RuleSelectionError('INCOMPLETE',reason='Delivered guidance exceeds byte ceiling')
            result=dict(selection_digest=cache_key,policy_digest=self.digest,task_digest=task_digest(task),facts=facts,
                selected_ids=sorted(selected),selected_entries=[deepcopy(self._rows[k]) for k in sorted(selected)],delivery_ids=delivery,mandatory_ids=sorted(mandatory),aliases=aliases,entries=entries,
                conservative_mandatory_ids=sorted(k for k in mandatory if k in self._rules and self._applicable(self._rules[k],facts)[1]),
                recommended_not_selected=[k for k in recommended if k not in selected],
                selected_by_level={level:sum(k in self._rules and self._rules[k]['level']==level for k in selected) for level in _LEVELS},
                instruction_bytes=sum(len(bodies[k]) for k in delivery),before_deduplication_bytes=sum(map(len,bodies.values())),
                duplicate_instruction_bytes_removed=sum(map(len,bodies.values()))-sum(len(bodies[k]) for k in delivery),
                cache='MISS',instructions_delivered='NOT_RUN',actual_token_usage=None,semantic_quality='NOT_QUALIFIED',status='READY')
            if len(self._cache)>=64:self._cache.pop(next(iter(self._cache)))
            self._cache[result['selection_digest']]=deepcopy(result)
            return result
        try:return self._monitor.measure('rules.select',operation)
        except Exception:
            self._rejected+=1;self._monitor.cache('REQUEST_FAILED');raise

    def _verify(self,selected,max_bytes):
        bodies={};unique={};total=0
        for key in selected:
            row=self._rows[key]
            try:raw=self._reader(row['path'])
            except Exception:raise RuleSelectionError('SOURCE_UNAVAILABLE',ids=[key]) from None
            if type(raw) is not bytes or not 0 < len(raw) <= 1048576 or b'\0' in raw or 'sha256:'+hashlib.sha256(raw).hexdigest()!=row['digest']:
                raise RuleSelectionError('SOURCE_CHANGED',ids=[key])
            try:raw.decode('utf-8',errors='strict')
            except UnicodeError:raise RuleSelectionError('SOURCE_CHANGED',ids=[key]) from None
            if row['digest'] not in unique:
                unique[row['digest']]=raw;total+=len(raw)
            if total>max_bytes:raise RuleSelectionError('INCOMPLETE',reason='Required context exceeds byte ceiling')
            bodies[key]=unique[row['digest']]
        return bodies

    def statistics(self):
        return dict(policy_digest=self.digest,available_rules=len(self._rules),cache_hits=self._hits,cache_misses=self._misses,
                    cached_selections=len(self._cache),cache_scope='PROCESS_RAM_REVERIFIED_SOURCE_BYTES',
                    rejected_operations=self._rejected,actual_token_usage=None,performance=self._monitor.report())
