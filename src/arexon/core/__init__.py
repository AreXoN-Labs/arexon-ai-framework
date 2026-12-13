"""C01 bounded in-process validation ingress. No public raw-port executor."""
import time
from arexon.contracts import envelope
from arexon.contracts.validation import ContractError, strict_json, validate_port


def invoke(port, raw, callback=None):
    """Only P02 validation is implemented here; callbacks are trusted internal observers.

    Other port schemas can be checked but their later-package effects never dispatch.
    Caller-supplied code must already be admitted by the host; JSON cannot name it.
    """
    start=time.monotonic()
    try:
        request = validate_port(port, strict_json(raw))
        if port != 'P02':
            return envelope('contract.validate', 'UNSUPPORTED', message='Port execution belongs to a later package.')
    except KeyboardInterrupt:
        return envelope('contract.validate','CANCELLED',message='Validation cancelled before invocation.')
    except (ValueError, TypeError, KeyError) as error:
        code = error.code if isinstance(error, ContractError) else 'INVALID_INPUT'
        return envelope('contract.validate', code, message='Request rejected before invocation.')
    try:
        deadline=start+request['deadline_ms']/1000
        if time.monotonic()>=deadline:
            return envelope('contract.validate','DENIED',message='Operation deadline expired before invocation.')
        if callback is not None:
            callback(request)
        if time.monotonic()>=deadline:
            return envelope('contract.validate','DENIED',message='Operation deadline expired; no completion claim.')
        return envelope('contract.validate')  # Do not echo private request payloads.
    except KeyboardInterrupt:
        return envelope('contract.validate', 'CANCELLED', message='Trusted observer cancelled.')
    except Exception:
        return envelope('contract.validate', 'FAILED', message='Trusted observer failed; details withheld.')
