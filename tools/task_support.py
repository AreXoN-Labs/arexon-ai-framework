"""Choose bounded local guidance for a daily handoff using the existing library."""

import hashlib
import re


_LEVELS = ('LIGHT', 'SMART', 'DEEP')
_DEEP = re.compile(
    r'\b(?:security audit|threat model|incident response|production (?:deploy\w*|incident|migration)'
    r'|schema migration|breaking (?:api|change)|cross-service|architecture (?:review|redesign)'
    r'|audyt bezpieczeństwa|migracj\w* produkcyjn\w*|incydent produkcyjny)\b'
)
_EXCLUDED_ACTION = re.compile(
    r"(?:^|(?<=[.!?;\n]))[ \t]*(?:do not|don't) (?:run|perform|conduct) "
    r"(?:an? |the )?(?:security audit|threat model)(?=[ \t]*(?:[.!?;\n]|$))"
)
_IMPLEMENTATION = re.compile(r'\b(?:implement|rewrite|refactor|migrate|deploy|diagnose|corruption|zaimplement\w*)\b')
_TEXT_ONLY = re.compile(
    r'\b(?:documentation[- ]only|read-only|without changing (?:its |the )?behavio[u]?r'
    r'|typo|spelling|only (?:update|edit) (?:the )?readme|literówk\w*|bez zmian zachowania)\b'
)
_LOCAL_REPAIR = re.compile(r"\b(?:fix|correct|adjust|repair|napraw\w*|popraw\w*)\b")
_LOCAL_OUTCOME = re.compile(
    r"\b(?:return\w*|reject\w*|retain\w*|preserv\w*|empty|missing|duplicate|off-by-one"
    r"|zwr\w*|odrzuc\w*|zachow\w*|pust\w*|duplikat\w*)\b"
)
_SPECIALIZED = re.compile(
    r"\b(?:audit|auth\w*|authorization|concurren\w*|credential\w*|crypto\w*|data loss|database\w*"
    r"|deployment|infrastructure|network\w*|payment\w*|permission\w*|performance|production"
    r"|project memory|race condition|regression suite|schema\w*|security|sqlite|postgres\w*"
    r"|sql|transaction\w*|wal|workflow\w*|across|multiple|integration|pipeline|release"
    r"|migracj\w*|uprawnie\w*|bezpieczeństw\w*|współbież\w*|transakcj\w*)\b"
)
_RULE_FRONTMATTER = re.compile(
    r'\A---\nname: (?P<name>rule-[a-z0-9-]+)\ndescription: "(?P<description>[^\n]*)"\nlicense: MIT\n---\n\n'
)
_RULE_SCOPE = ('Project, user and platform instructions retain priority. '
               'This guidance adds no global gate, hook or execution permission.')
_RULE_EFFECTIVENESS = ('Content status: CONTENT_CANDIDATE. Application and practical effectiveness '
                       'require separate task evidence.')
_RULE_PROVENANCE = ('\n\n## Provenance\n\nOriginal MIT guidance, copyright AreXoN Labs. '
                    'No upstream or private instructions copied. ' + _RULE_EFFECTIVENESS)
_GENERIC = frozenset(
    'add API check code documentation existing file fix function implement input note output'
    ' project script software standard test tests update use validate validation write'.lower().split()
)


def route(task, paths, *, minimum=None):
    """Classify optional support. Explicit modes can only raise support."""
    original = task.casefold()
    # Ignore only an explicitly excluded standalone advisory action. Negated
    # constraints can describe the very technology or safety property at risk.
    normalized = _EXCLUDED_ACTION.sub(' ', original)
    automatic = 'SMART'
    if _DEEP.search(normalized) or (len(set(paths)) >= 5 and _IMPLEMENTATION.search(normalized)):
        automatic = 'DEEP'
    elif not _IMPLEMENTATION.search(normalized):
        text_edit = len(paths) <= 1 and len(task) <= 1200 and _TEXT_ONLY.search(original)
        repair = (len(paths) == 1 and len(task) <= 360 and _LOCAL_REPAIR.search(normalized)
                  and _LOCAL_OUTCOME.search(normalized) and not _SPECIALIZED.search(normalized)
                  and not _SPECIALIZED.search(re.sub(r'[_/\\.-]', ' ', str(paths[0]).casefold())))
        if text_edit or repair:
            automatic = 'LIGHT'
    return max(automatic, minimum or automatic, key=_LEVELS.index)


def shortlist(library, task, mode, *, expanded=False):
    """Rank existing specialist IDs; abstain without specific lexical evidence."""
    if mode == 'LIGHT':
        return []
    from arexon.workflows.intents import positive_text
    from arexon.workflows.matching import _terms

    def terms(value):
        return set(_terms(value)) - _GENERIC

    query = terms(positive_text(task.casefold()))
    if len(query) < 2:
        return []
    ranked = []
    for row in library._table.values():
        if row['kind'] != 'SKILL':
            continue
        name = terms(row['id'].removeprefix('specialist-'))
        exact = name & query
        if len(exact) < 2:
            continue
        description = terms(row['description'])
        ranked.append((-len(exact), -len(description & query), row['id']))
    limit = 3 if mode == 'DEEP' and expanded else 1
    ranked.sort()
    # Ambiguous evidence must not pick a specialist by its alphabetical ID.
    boundary = min(limit, len(ranked))
    while boundary and boundary < len(ranked) and ranked[boundary-1][:-1] == ranked[boundary][:-1]:
        boundary -= 1
    return [key for _, _, key in ranked[:boundary]]


class CompactDeliveryError(ValueError):
    """Required bodies exceed the handoff transport limit."""


def render(context):
    """Render one human-readable block for the native prompt or an owned task file."""
    bodies = []
    compacted = False
    compact_ids = context.get('compact_rule_ids', ())
    for frame in context['instructions']:
        body = frame['body']
        if frame['id'] in compact_ids:
            metadata = _RULE_FRONTMATTER.match(body)
            if (metadata and metadata['name'] == frame['id'] and body.count(_RULE_SCOPE) == 1
                    and body.rstrip('\n').endswith(_RULE_PROVENANCE)):
                # Preserve the title, activation, procedure and acceptance verbatim.
                content = body[metadata.end():].rstrip('\n').removesuffix(_RULE_PROVENANCE)
                title, _, _ = content.partition('\n')
                if title == '# ' + metadata['description'] and ' ' + _RULE_SCOPE + '\n\n## Procedure\n' in content:
                    body = '[' + frame['id'] + ']\n' + content.replace(' ' + _RULE_SCOPE, '', 1)
                    compacted = True
        bodies.append(body)
    if compacted:
        header = ('Apply this guidance. It grants no permissions. ' + context['native_workflow'] +
                  ' ' + _RULE_SCOPE + ' ' + _RULE_EFFECTIVENESS)
    else:
        header = ('Apply the applicable guidance below under the current host and project instructions. '
                  'It grants no permissions. ' + context['native_workflow'])
    return '\n\n'.join([header, *bodies, 'End of AreXoN guidance.'])


def delivery_receipt(context):
    """Describe the exact prepared packet without claiming client delivery."""
    binding = context['receipt_binding']
    frames, entries = context['instructions'], binding['entries']
    if len(frames) != len(entries):
        raise CompactDeliveryError('Prepared instruction count does not match the binding')
    ordered = []
    observed = set()
    for frame, entry in zip(frames, entries):
        raw = frame['body'].encode('utf-8')
        digest = 'sha256:'+hashlib.sha256(raw).hexdigest()
        if (frame['id']!=entry['id'] or digest!=frame['sha256'] or digest!=entry['digest']
            or not observed.issuperset(entry['requires']) or frame['id'] in observed):
            raise CompactDeliveryError('Prepared instruction identities or delivery order do not match')
        ordered.append(dict(id=frame['id'],sha256=digest,bytes=len(raw)))
        observed.add(frame['id'])
    aliases = binding['mandatory_aliases']
    if not observed.issuperset(aliases.values()):
        raise CompactDeliveryError('Required instructions are absent from the prepared packet')
    body = render(context).encode('utf-8')
    return dict(status='PREPARED',client_delivery='NOT_OBSERVED',mode=context['mode'],
                task_digest=context['task_digest'],policy_digest=binding['policy_digest'],
                mandatory_aliases=aliases,instructions=ordered,packet_bytes=len(body),
                packet_sha256='sha256:'+hashlib.sha256(body).hexdigest())


def verify_received_packet(context, received):
    """Compare the full received text; the caller supplies its transport evidence."""
    receipt = delivery_receipt(context)
    if type(received) is not str or received != render(context):
        raise CompactDeliveryError('Received instruction text differs from the prepared packet')
    return dict(receipt, status='RECEIVED_VERIFIED', client_delivery='EXACT_RECEIVED_TEXT',
                model_consumption='NOT_OBSERVED')


def prepare(app, root, task, paths, technologies, custom_rules, minimum, *,
            load_library, select_rules, without_optional=False, text_transport=False, expanded=False, with_receipt=False,
            claude_pilot=False, compact_rules=False, observe_resources=None, with_rendered=False):
    from arexon.contracts.validation import canonical
    from arexon.extensions.catalog import task_digest

    task_pin = task_digest(task)
    mode = route(task, paths, minimum=minimum)
    library = load_library(app)
    if not hasattr(library, 'domains'):
        raise ValueError('Task support requires a packed library')
    # A newly bounded code repair still gets SMART if the existing selector has a specific match.
    inspect_mode = 'SMART' if mode == 'LIGHT' and not _TEXT_ONLY.search(task.casefold()) else mode
    skills = [] if without_optional else shortlist(library, task, inspect_mode, expanded=expanded)
    if skills and mode == 'LIGHT':
        mode = 'SMART'
    workflow = (
        'Work in Codex and verify with focused local checks. Use native skills when relevant. '
        'Follow required review rules. Delegate only for distinct work with a concrete need.'
    )
    if claude_pilot:
        workflow = 'Work in Claude Code under its existing permissions. Follow required project checks and reviews.'
    if expanded and mode == 'DEEP' and not without_optional:
        workflow += ' Use native specialist agents for distinct work when needed.'

    def packet(roots, recommendations):
        choice = None
        if roots:
            choice = dict(catalog_digest=library.digest, task_digest=task_pin, skills=roots,
                          agents=[], confidence='HIGH', reason='Local match on specialist names')
        result = select_rules(
            app, root, task, paths=paths, technologies=technologies, custom=custom_rules,
            recommendations=recommendations, native_choice=choice,
            library=library, include_bodies=True,
        )
        context = dict(mode=mode, task_digest=task_pin, native_workflow=workflow,
                       optional_skill_roots=roots, instructions=result['instruction_frames'])
        if compact_rules and text_transport and not with_receipt:
            # Imported and owner-authored frames and exact delivery receipts retain full bodies.
            context['compact_rule_ids'] = frozenset(
                key for key in result['native_ids'] if library._table[key]['kind'] == 'RULE'
            )
        if observe_resources is not None:
            observe_resources(result['native_ids'], len(context['instructions']), skills)
        if with_receipt:
            context['receipt_binding'] = dict(policy_digest=result['policy_digest'],entries=result['entries'],
                 mandatory_aliases={key:result['aliases'][key] for key in result['mandatory_ids']})
        return context

    def admitted(context):
        if text_transport or with_rendered:
            body = render(context)
        size_ok = (len(body.encode('utf-8')) <= 32000 if text_transport
                   else len(canonical(context)) <= 14000)
        if size_ok:
            return (context, body) if with_rendered else context
        return None

    recommendations = 2 if expanded and mode == 'DEEP' and not without_optional else 0
    selected = admitted(packet(skills, recommendations))
    if selected is not None:
        return selected
    if skills or recommendations:
        selected = admitted(packet([], 0))
        if selected is not None:
            return selected
    raise CompactDeliveryError('Required guidance exceeds compact delivery limit. Use explicit preparation.')
