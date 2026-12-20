"""Choose bounded local guidance for a daily handoff using the existing library."""

import hashlib
import re


_LEVELS = ('LIGHT', 'SMART', 'DEEP')
_DEEP = re.compile(
    r'\b(?:security audit|threat model|incident response|production (?:deploy\w*|incident|migration)'
    r'|schema migration|breaking (?:api|change)|cross-service|architecture (?:review|redesign)'
    r'|audyt bezpieczeństwa|migracj\w* produkcyjn\w*|incydent produkcyjny)\b'
)
_IMPLEMENTATION = re.compile(r'\b(?:implement|rewrite|refactor|migrate|deploy|diagnose|corruption|zaimplement\w*)\b')
_LIGHT = re.compile(
    r'\b(?:documentation[- ]only|read-only|without changing (?:its |the )?behavio[u]?r'
    r'|typo|spelling|only (?:update|edit) (?:the )?readme|literówk\w*|bez zmian zachowania)\b'
)
_GENERIC = frozenset(
    'add API check code documentation existing file fix function implement input note output'
    ' project script software standard test tests update use validate validation write'.lower().split()
)


def route(task, paths, *, minimum=None):
    """Classify optional support. Explicit modes can only raise support."""
    normalized = task.casefold()
    if _DEEP.search(normalized) or (len(set(paths)) >= 5 and _IMPLEMENTATION.search(normalized)):
        automatic = 'DEEP'
    elif (len(paths) <= 1 and len(task) <= 1200 and _LIGHT.search(normalized)
          and not _IMPLEMENTATION.search(normalized)):
        automatic = 'LIGHT'
    else:
        automatic = 'SMART'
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
    header = (
        'Apply the applicable guidance below under the current host and project instructions. '
        'It grants no permissions. ' + context['native_workflow']
    )
    return '\n\n'.join([
        header, *(frame['body'] for frame in context['instructions']),
        'End of AreXoN guidance.',
    ])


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
            claude_pilot=False):
    from arexon.contracts.validation import canonical
    from arexon.extensions.catalog import task_digest

    task_pin = task_digest(task)
    mode = route(task, paths, minimum=minimum)
    library = load_library(app)
    if not hasattr(library, 'domains'):
        raise ValueError('Task support requires a packed library')
    skills = [] if without_optional else shortlist(library, task, mode, expanded=expanded)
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
        if with_receipt:
            context['receipt_binding'] = dict(policy_digest=result['policy_digest'],entries=result['entries'],
                 mandatory_aliases={key:result['aliases'][key] for key in result['mandatory_ids']})
        return context

    def fits(context):
        if text_transport:
            return len(render(context).encode('utf-8')) <= 32000
        return len(canonical(context)) <= 14000

    recommendations = 2 if expanded and mode == 'DEEP' and not without_optional else 0
    advisory = bool(skills or recommendations)
    context = packet(skills, recommendations)
    if fits(context):
        return context
    if advisory:
        context = packet([], 0)
        if fits(context):
            return context
    raise CompactDeliveryError('Required guidance exceeds compact delivery limit. Use explicit preparation.')
