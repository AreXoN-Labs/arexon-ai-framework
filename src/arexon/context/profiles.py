"""MVP profiles bound only optional agent work."""

from arexon.contracts.validation import canonical, identity, require, strict_json


_OPTIONAL_SLOTS = {"ECO": 0, "BALANCED": 0, "QUALITY": 1, "DEEP AUDIT": 2}
_REQUIRED_IDS = ("instructions", "security_checks", "tests", "agents")


def _ordered_ids(values):
    require(type(values) is list and len(values) <= 4096,
            "INVALID_INPUT profile identifiers")
    require(all(type(value) is str and 0 < len(value) <= 128 for value in values),
            "INVALID_INPUT profile identifier")
    require(len(set(values)) == len(values), "CONFLICT duplicate profile identifier")


def plan_profile(profile, *, required_work, optional_agents, available_slots):
    """Keep ordered mandatory work intact and cap the prequalified optional list.

    The caller owns mandatory-work discovery and queues its separate review.
    A profile plan grants no execution capacity or permission.
    """
    require(type(profile) is str and profile in _OPTIONAL_SLOTS, "INVALID_INPUT profile")
    require(type(required_work) is dict
            and set(required_work) == {*_REQUIRED_IDS, "independent_review"}
            and type(required_work["independent_review"]) is bool,
            "INVALID_INPUT mandatory profile work")
    for name in _REQUIRED_IDS:
        _ordered_ids(required_work[name])
    _ordered_ids(optional_agents)
    require(type(available_slots) is int and 0 <= available_slots <= 4096,
            "INVALID_INPUT available slots")
    require(not set(required_work["agents"]).intersection(optional_agents),
            "CONFLICT mandatory agent declared optional")
    required = strict_json(canonical(required_work))
    slots = min(_OPTIONAL_SLOTS[profile], available_slots)
    return {
        "profile": profile,
        "required_work": required,
        "required_work_digest": identity(required),
        "selected_optional_agents": optional_agents[:slots],
        "deferred_optional_agents": optional_agents[slots:],
        "separate_review_reservation_required": required["independent_review"],
    }
