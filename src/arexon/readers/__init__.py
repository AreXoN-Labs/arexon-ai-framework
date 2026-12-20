"""C03 explicit metadata-only source identity; discovery and paging are later packages."""

from arexon.contracts.validation import ContractError
from arexon.policies import portable_path


def windows_entry(backend, parent, name, *, directory=False, read=False, git_directory=False):
    # Every parent is pinned by the caller. No ambient path, alternate stream,
    # or unverified component can be inserted between the anchor and this open.
    if not (git_directory and directory and name == '.git') and portable_path(name) != [name]:
        raise ContractError('DENIED')
    path = parent / name
    if len(str(path)) > 240:
        raise ContractError('INCOMPLETE')
    handle = backend.open(path, directory=directory, read=read, source=True, exact_name=True)
    return path, handle
