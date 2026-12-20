"""Provider-neutral normalization of supplied native model listing metadata.

No model is invoked, configured or authenticated here. Discovery is not proof of
invocation availability, account entitlement or actual capabilities in a session.
Unknown future IDs/effort names survive normalization; absent capability evidence
remains unknown. Omitted model/effort means inherit the current client settings.
"""
from copy import deepcopy


class ModelCatalogError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _need(condition, code='INVALID_CATALOG'):
    if not condition:
        raise ModelCatalogError(code)


def _identifier(value):
    _need(type(value) is str and 0 < len(value) <= 256 and
          all(char.isprintable() and not char.isspace() for char in value))
    return value


def _text(value, limit):
    _need(type(value) is str and len(value) <= limit and
          not any(ord(char) < 32 and char not in '\n\t' for char in value))
    return value


def normalize(rows):
    """Normalize up to 2048 supplied native rows, sorted by exact model ID.

    Unknown extra native fields are ignored. Missing/None fields stay unknown;
    supported_in_api=False does not hide a model listed for the Codex client.
    Only native visibility='list' is selectable; other visibility is retained but
    does not establish client selection eligibility.
    """
    _need(type(rows) is list and len(rows) <= 2048)
    models = []
    seen = set()
    for row in rows:
        _need(type(row) is dict)
        model_id = _identifier(row.get('slug'))
        _need(model_id not in seen, 'DUPLICATE_MODEL')
        seen.add(model_id)
        display = row.get('display_name')
        if display is not None:
            _text(display, 1024)
        visibility = row.get('visibility')
        if visibility is not None:
            _identifier(visibility)
        api = row.get('supported_in_api')
        _need(api is None or type(api) is bool)
        window = row.get('context_window')
        _need(window is None or type(window) is int and 0 < window <= 10**12)
        modalities = row.get('input_modalities')
        if modalities is not None:
            _need(type(modalities) is list and len(modalities) <= 128)
            modalities = [_identifier(value) for value in modalities]
            _need(len(modalities) == len(set(modalities)))
        levels = row.get('supported_reasoning_levels')
        if levels is not None:
            _need(type(levels) is list and len(levels) <= 128)
            normalized_levels = []
            for level in levels:
                _need(type(level) is dict)
                effort = _identifier(level.get('effort'))
                description = level.get('description')
                if description is not None:
                    _text(description, 8192)
                normalized_levels.append(dict(effort=effort, description=description))
            _need(len({level['effort'] for level in normalized_levels}) == len(levels))
            levels = normalized_levels
        default = row.get('default_reasoning_level')
        if default is not None:
            _identifier(default)
            _need(levels is None or default in {level['effort'] for level in levels}, 'INCONSISTENT_REASONING')
        discovery = 'LISTED' if visibility == 'list' else 'HIDDEN' if visibility == 'hide' else 'UNKNOWN'
        models.append(dict(id=model_id, display_name=display, visibility=visibility,
                           discovery=discovery, context_window=window,
                           input_modalities=modalities, reasoning_levels=levels,
                           default_reasoning_level=default,
                           capabilities=dict(api=api, reasoning=None if levels is None else bool(levels)),
                           observation='LISTING_ONLY', invocation='NOT_RUN'))
    return sorted(models, key=lambda model: model['id'])


def _checked(catalog):
    _need(type(catalog) is list and len(catalog) <= 2048)
    rows = []
    keys = {'id', 'display_name', 'visibility', 'discovery', 'context_window',
            'input_modalities', 'reasoning_levels', 'default_reasoning_level',
            'capabilities', 'observation', 'invocation'}
    for model in catalog:
        _need(type(model) is dict and set(model) == keys)
        capabilities = model['capabilities']
        _need(type(capabilities) is dict and set(capabilities) == {'api', 'reasoning'})
        rows.append(dict(slug=model['id'], display_name=model['display_name'],
                         visibility=model['visibility'], context_window=model['context_window'],
                         input_modalities=model['input_modalities'],
                         supported_reasoning_levels=model['reasoning_levels'],
                         default_reasoning_level=model['default_reasoning_level'],
                         supported_in_api=capabilities['api']))
    checked = normalize(rows)
    _need(checked == catalog)
    return checked


def page(catalog, *, offset=0, limit=20):
    """Return a detached deterministic page with a bounded numeric continuation."""
    checked = _checked(catalog)
    _need(type(offset) is int and 0 <= offset <= len(checked), 'INVALID_PAGE')
    _need(type(limit) is int and 1 <= limit <= 100, 'INVALID_PAGE')
    stop = min(offset + limit, len(checked))
    return dict(models=deepcopy(checked[offset:stop]), total=len(checked),
                next_offset=stop if stop < len(checked) else None,
                observation='LISTING_ONLY', invocation='NOT_RUN')


def _capability(model, name):
    if name in model['capabilities']:
        return model['capabilities'][name]
    if name.startswith('input:') and name[6:]:
        modalities = model['input_modalities']
        return None if modalities is None else name[6:] in modalities
    return None


def select(catalog, *, model_id=None, reasoning=None, required_capabilities=()):
    """Validate requested metadata selection, never perform model routing.

    Explicit effort requires an explicit observed model. Requirements against an
    inherited, unidentified model cannot be verified. No supported effort names
    or model generations are hardcoded. Omitted effort is left to client defaults.
    """
    checked = _checked(catalog)
    _need(type(required_capabilities) in (tuple, list) and len(required_capabilities) <= 128, 'INVALID_REQUIREMENTS')
    for capability in required_capabilities:
        _identifier(capability)
    _need(len(required_capabilities) == len(set(required_capabilities)), 'INVALID_REQUIREMENTS')
    if model_id is None:
        _need(reasoning is None and not required_capabilities, 'UNVERIFIED_INHERITED_MODEL')
        return dict(mode='INHERIT_CURRENT', model=None, reasoning=None, capabilities={},
                    observation='INHERITED_SETTINGS_UNVERIFIED', invocation='NOT_RUN')
    _identifier(model_id)
    model = next((value for value in checked if value['id'] == model_id), None)
    _need(model is not None, 'MODEL_UNAVAILABLE')
    _need(model['discovery'] == 'LISTED', 'MODEL_NOT_LISTED')
    if reasoning is not None:
        _identifier(reasoning)
        _need(model['reasoning_levels'] is not None, 'REASONING_UNKNOWN')
        _need(reasoning in {level['effort'] for level in model['reasoning_levels']}, 'REASONING_UNAVAILABLE')
    capabilities = dict(model['capabilities'])
    for capability in required_capabilities:
        support = _capability(model, capability)
        _need(support is not None, 'CAPABILITY_UNKNOWN')
        _need(support is True, 'CAPABILITY_UNAVAILABLE')
        capabilities[capability] = support
    return dict(mode='EXPLICIT', model=model_id, reasoning=reasoning,
                capabilities=capabilities, observation='LISTING_ONLY', invocation='NOT_RUN')
