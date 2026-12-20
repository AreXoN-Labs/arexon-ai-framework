# Explicit local MCP stdio adapter

`arexon.cli.mcp` implements an original dependency-free **MCP2025-11-25**
legacy stdio subset. It does not claim support for the stateless2026 revision,
HTTP, experimental Tasks, subscriptions, sampling, roots, elicitation, arbitrary
JSON Schema, binary/audio/image contents or native Codex interoperability.
The host admits the installed artifact through C09 before importing this module.
No process, service, network connection or client configuration starts on import.

## Host registration

```python
from arexon.cli.mcp import (
    MCPServer, RegisteredTool, RegisteredResource, serve_stdio,
)

schema = {
    "type": "object", "properties": {},
    "required": [], "additionalProperties": False,
}
server = MCPServer(
    [RegisteredTool("catalog", "Read approved metadata.", schema,
                    lambda arguments, context: approved_catalog())],
    [RegisteredResource("arexon://scope", "Approved scope", "text/plain",
                        lambda context: approved_scope_text())],
    client_id="owner-selected-client",
    allowed_tools=["catalog"],
    allowed_resources=["arexon://scope"],
)
# At an explicitly invoked host entry point, after normal artifact admission:
# report = serve_stdio(server, sys.stdin.buffer, sys.stdout.buffer)
```

The two example callbacks stand for trusted host implementations, not imported
names or executable JSON. Actual source reads and tool effects must still use
existing host permission/FILE contracts. Wire `clientInfo`, descriptions and tool
arguments confer no authority. The fixed client ID is host configuration, not
cryptographic identity authentication. An optional trusted
`authorize(method, name, client_id)` callback can check live authority before the
operation and after its result. Only exact pre-registered and allowed names/URIs
are callable/readable. Discovery does not activate a new tool.

An optional host-supplied `instructions` string (at most2048 UTF-8 bytes) is
returned in initialize for discovery guidance. It is omitted by default, is
not sourced from wire client claims and grants no permissions.

The server negotiates the pinned legacy protocol with initialize/initialized,
then supports ping, paginated tools/list and resources/list, tools/call and
resources/read. Cursors bind the exact visible registry. Input schemas use the
existing closed C01 subset; tool arguments and structured results consequently
use strict bounded JSON with integer numeric values. Resource replies are UTF-8
text. Unsupported input, foreign IDs, stale cursors and unregistered names fail
without dispatch. Invalid tool arguments and callback failures return tool-level
`isError`; callback exception text is not exported.

## Existing-process client and cancellation

`MCPStdioClient(binary_input, binary_output, allowed_tools=(),
allowed_resources=(), timeout_seconds=30)` uses pipes supplied by the approved
host. It launches nothing. Call initialize(), list_tools()/list_resources(),
call_tool(name, arguments), read_resource(uri), ping() and close(). A registry
listing never adds names to the host allowlist. Process creation and termination
remain caller responsibilities; close does not kill a native process.

The stdio reader remains responsive while one registered callback runs in a
worker thread. Callbacks receive `(arguments, RequestContext)`; resource readers
receive `RequestContext`. They should check `context.cancelled` or call
`context.check_cancelled()` around work. Cancellation, EOF or host shutdown signals
pending callbacks. Noncooperative work cannot be forcibly stopped; shutdown
reports pending UNKNOWN instead of success. Effects already performed are not
rolled back. Requests are never automatically retried and IDs cannot redispatch
an earlier effect. The client sends cancellation on timeout, seals an uncertain
connection and does not cancel initialize, as required by the pinned lifecycle.

Message size, message count, registry count and schemas are bounded. Callback
deadlines are cooperative; a blocking trusted function cannot be preempted. Pipe reads and writes have deadlines where requests are active. This
initial transport uses POSIX selectable pipe descriptors (local macOS/Linux
mechanism); Windows and arbitrary stream objects are not qualified.

## Verification boundaries and protocol references

Tests use owned Python child-process pipes and actual JSON-RPC bytes. They are
source-only integration, not a Codex client connection or installed artifact
qualification. Registered callbacks execute under inherited process permissions;
MCP is not a sandbox and this adapter enables no global configuration or hooks.

The implementation is independently authored MIT code. No MCP SDK or upstream
implementation is copied. The normative references are the pinned
[lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle),
[stdio transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports),
[cancellation](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/cancellation),
[tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) and
[resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources).
The selected revision is an explicit compatibility target, not a claim that it is
the newest protocol revision. Full UCF015/016 acceptance remains independent of
these local mechanism tests, including any later HTTP/client/native qualification.
