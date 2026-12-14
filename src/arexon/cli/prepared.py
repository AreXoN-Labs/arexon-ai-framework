"""Bind an already prepared hybrid session to existing C08 CLI views.

Trusted host API only: no import discovery, model invocation, FILE acquisition,
state write, client launch or permissions are introduced by this composition.
"""
import io
from arexon.cli.semantic import SelectionSession
from arexon.contracts.validation import ContractError,canonical,identity,strict_json


def _need(value,code='DRIFT'):
    if not value:raise ContractError(code)


class HybridCLIHost:
    def __init__(self,session,original_packet,preparation):
        _need(type(session) is SelectionSession,'INVALID_INPUT')
        self._session=session;self._host=session.current_host()
        meta=self._host.client_metadata()
        _need(type(preparation) is dict and preparation.get('context_plan_digest')==meta['plan_digest'])
        _need(preparation.get('scope_key')==meta['scope_key'])
        original=strict_json(canonical(original_packet));self._original_pin=identity(original)
        # Narrow read-only coupling to the frozen session's owned packet. It has
        # no public original-packet getter; do not modify the selector to add one.
        _need(self._original_pin==identity(session._packet))
        stages=preparation.get('stage_selection');_need(type(stages) is list,'INVALID_INPUT')
        try:
            req=original['requirements']
            original['requirements']=dict(format_version='2.0',
                skill_ids=sorted({k for s in stages for k in s['root_skill_ids']}),
                agent_ids=sorted({k for s in stages for k in s['agent_ids']}),
                actions=sorted(req['actions']),agent_sources=req['agent_sources'])
            mandatory=set(meta['selection']['mandatory_instruction_ids'])
            for descriptor in original['instructions']:
                if descriptor['instruction_id'] in mandatory:descriptor['mandatory']=True
        except (KeyError,TypeError,ValueError):
            raise ContractError('INVALID_INPUT') from None
        # Reconstruct only the adapter projection, never selection policy. The
        # prepared host's exact request digest must independently agree.
        _need(identity(original)==meta['selection']['request_digest'])
        self._request=canonical(original);self._plan=meta['plan_digest'];self._scope=meta['scope_key']

    def __reduce__(self):raise TypeError('Prepared CLI hosts are not persisted grants')

    def run(self,arguments,stream):
        _need(self._session.current_host() is self._host)
        meta=self._host.client_metadata()
        _need(meta['plan_digest']==self._plan and meta['scope_key']==self._scope)
        packet=strict_json(stream.read(1048577))
        _need(identity(packet)==self._original_pin)
        return self._host.run(arguments,io.BytesIO(self._request))
