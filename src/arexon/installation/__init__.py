"""C09 runtime inspection. No project/database/client/configuration access."""
import platform
import sys
from arexon import __version__


def observe_runtime():
    return {'application_version': __version__, 'python_version': platform.python_version(),
            'implementation': sys.implementation.name, 'os': platform.system(),
            'architecture': platform.machine(), 'isolated': bool(sys.flags.isolated),
            'no_site': bool(sys.flags.no_site), 'bytecode_writes': not sys.dont_write_bytecode,
            'third_party_runtime_dependencies': 0, 'observation_scope': 'CURRENT_PROCESS_RUNTIME_ONLY',
            'project_state': 'NOT_RUN', 'native_clients': 'NOT_RUN', 'token_usage': None}
