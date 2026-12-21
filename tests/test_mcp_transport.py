"""MCP stdio boundary tests, using owned real child-process pipes."""
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))  # Explicit source-only child fixture; not C09 admission.

from arexon.cli.mcp import MCPServer, MCPStdioClient, MCPError, RegisteredTool, RegisteredResource, serve_stdio

ROOT=Path(__file__).resolve().parents[1]
EMPTY=dict(type='object',properties={},required=[],additionalProperties=False)
ARG=dict(type='object',properties={'text':dict(type='string',maxLength=128)},required=['text'],additionalProperties=False)


def fixture_server():
    calls=[]
    def echo(args,ctx):
        ctx.check_cancelled();calls.append(args['text']);return dict(echo=args['text'],call=len(calls))
    def wait(args,ctx):
        while not ctx.cancelled:time.sleep(.005)
        ctx.check_cancelled()
    return MCPServer([RegisteredTool('echo','Echo owned text.',ARG,echo),RegisteredTool('wait','Cooperative fixture.',EMPTY,wait),RegisteredTool('large','Large bounded reply.',EMPTY,lambda a,c:dict(text='x'*150000))],
        [RegisteredResource('arexon://owned','Owned fixture','text/plain',lambda ctx:'Original owned resource.')],
        client_id='owned-test',allowed_tools=['echo','wait','large'],allowed_resources=['arexon://owned'])


class MCPPipeTests(unittest.TestCase):
    def child(self):
        process=subprocess.Popen([sys.executable,'-I','-S','-B',str(Path(__file__).resolve()),'--fixture-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        self.addCleanup(self.cleanup,process);return process
    def cleanup(self,p):
        if p.stdin and not p.stdin.closed:p.stdin.close()
        p.wait(timeout=3)
        if p.stdout:p.stdout.close()
        if p.stderr:p.stderr.close()

    def test_real_stdio_lifecycle_tool_and_resource(self):
        p=self.child();client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['echo'],allowed_resources=['arexon://owned'])
        init=client.initialize();self.assertEqual(init['protocolVersion'],'2025-11-25')
        self.assertIn('echo',[row['name'] for row in client.list_tools()['tools']])
        success=client.call_tool('echo',dict(text='Hello'))
        self.assertEqual(success['structuredContent'],dict(echo='Hello',call=1))
        self.assertEqual(success['_meta'],{'io.github.arexon-labs/tool-result-version':'1.0'})
        self.assertEqual(client.read_resource('arexon://owned')['contents'][0]['text'],'Original owned resource.')
        client.close();p.stdin.close();self.assertEqual(p.wait(timeout=3),0)

    def test_client_deny_does_not_dispatch_and_remote_invalid_args_is_error(self):
        p=self.child();client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['echo']);client.initialize()
        with self.assertRaises(MCPError):client.call_tool('wait',{})
        result=client.call_tool('echo',{'text':False});self.assertTrue(result['isError'])
        self.assertEqual(result['structuredContent'],dict(error='INVALID_ARGUMENTS',effects='NOT_INVOKED'))
        self.assertEqual(result['_meta'],{'io.github.arexon-labs/tool-result-version':'1.0'})
        self.assertEqual(result['content'][0]['text'],'Invalid supported tool arguments.')
        self.assertEqual(client.call_tool('echo',dict(text='after'))['structuredContent']['call'],1)

    def test_execution_error_uses_the_same_versioned_envelope(self):
        p=self.child()
        client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['large'],max_wire_bytes=262144)
        client.initialize()
        result=client.call_tool('large',{})
        self.assertTrue(result['isError'])
        self.assertEqual(result['structuredContent'],dict(error='RESPONSE_LIMIT',effects='UNKNOWN'))
        self.assertEqual(result['_meta'],{'io.github.arexon-labs/tool-result-version':'1.0'})

    def test_result_metadata_does_not_consume_a_previously_available_response_budget(self):
        tool=RegisteredTool('bounded','Bounded text.',EMPTY,lambda a,c:'x'*935,text_output=True)
        server=MCPServer([tool],[],client_id='owned',allowed_tools=['bounded'],max_wire_bytes=1024)
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',
                           params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='inert',version='1'))))
        server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        result=server.accept(dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name='bounded',arguments={})))['result']
        self.assertFalse(result['isError'])
        self.assertEqual(len(result['content'][0]['text']),935)
        self.assertNotIn('_meta',result)

    def test_performance_metadata_preserves_existing_version_at_wire_limit(self):
        def measured(args,ctx):
            ctx.performance=dict(selected_resources=['rule-synthetic']*32)
            return 'x'*860

        tool=RegisteredTool('bounded','Bounded text.',EMPTY,measured,text_output=True)
        server=MCPServer([tool],[],client_id='owned',allowed_tools=['bounded'],max_wire_bytes=1024)
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',
                           params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='inert',version='1'))))
        server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        result=server.accept(dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name='bounded',arguments={})))['result']
        self.assertEqual(result['content'][0]['text'],'x'*860)
        self.assertEqual(result['_meta'],{'io.github.arexon-labs/tool-result-version':'1.0'})

    def test_protocol_rejects_before_ready_unknown_resource_and_reused_id(self):
        p=self.child()
        def exchange(value):
            p.stdin.write(json.dumps(value).encode()+b'\n');p.stdin.flush();return json.loads(p.stdout.readline())
        self.assertIn('error',exchange(dict(jsonrpc='2.0',id=1,method='tools/list',params={})))
        init=exchange(dict(jsonrpc='2.0',id=2,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='inert',version='1'))));self.assertIn('result',init)
        p.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n');p.stdin.flush()
        self.assertIn('error',exchange(dict(jsonrpc='2.0',id=3,method='resources/read',params=dict(uri='file:///not-registered'))))
        self.assertIn('result',exchange(dict(jsonrpc='2.0',id=4,method='tools/call',params=dict(name='echo',arguments=dict(text='once')))))
        self.assertIn('error',exchange(dict(jsonrpc='2.0',id=4,method='tools/call',params=dict(name='echo',arguments=dict(text='twice')))))
        response=exchange(dict(jsonrpc='2.0',id=5,method='tools/call',params=dict(name='echo',arguments=dict(text='after'))));self.assertEqual(response['result']['structuredContent']['call'],2)

    def test_timeout_cancels_running_callback_without_retry(self):
        p=self.child();client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['wait'],timeout_seconds=1);client.initialize()
        with self.assertRaises(MCPError) as caught:client.call_tool('wait',{})
        self.assertEqual(caught.exception.code,'TIMEOUT');self.assertEqual(client.report()['requests_sent'],2)
        self.assertEqual(client.report()['automatic_retries'],0)

    def test_server_host_scope_not_self_declared_client_name(self):
        server=MCPServer([RegisteredTool('echo','Echo.',ARG,lambda a,c:dict(value=a['text']))],[],client_id='fixed',allowed_tools=[],allowed_resources=[])
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='administrator',version='1'))))
        server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        self.assertEqual(server.accept(dict(jsonrpc='2.0',id=2,method='tools/list'))['result']['tools'],[])
        self.assertIn('error',server.accept(dict(jsonrpc='2.0',id=3,method='tools/call',params=dict(name='echo',arguments=dict(text='no')))))


    def test_bad_json_and_invalid_id_do_not_dispatch(self):
        p=self.child()
        p.stdin.write(b'{invalid}\n');p.stdin.flush();bad=json.loads(p.stdout.readline())
        self.assertEqual(bad['error']['code'],-32700);self.assertIsNone(bad['id'])
        p.stdin.write(b'{"jsonrpc":"2.0","id":true,"method":"initialize","params":{}}\n');p.stdin.flush()
        bad=json.loads(p.stdout.readline());self.assertEqual(bad['error']['code'],-32600);self.assertIsNone(bad['id'])
        client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['echo']);client.initialize()
        self.assertEqual(client.call_tool('echo',dict(text='only'))['structuredContent']['call'],1)

    def test_eof_cooperatively_cancels_running_callback(self):
        p=self.child();client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['wait']);client.initialize()
        p.stdin.write(b'{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"wait","arguments":{}}}\n');p.stdin.flush()
        p.stdin.close();self.assertEqual(p.wait(timeout=3),0)
        self.assertEqual(p.stdout.read(),b'')

    def test_shutdown_marks_noncooperative_pending_unknown(self):
        started=threading.Event();release=threading.Event()
        def pending(args,ctx):started.set();release.wait(timeout=2);return dict(done=True)
        server=MCPServer([RegisteredTool('pending','Own fixture.',EMPTY,pending)],[],client_id='owned',allowed_tools=['pending'])
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='x',version='1'))));server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        thread=threading.Thread(target=server.accept,args=(dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name='pending',arguments={})),));thread.start()
        try:
            self.assertTrue(started.wait(timeout=1));self.assertEqual(server.close(wait_seconds=0)['status'],'CLOSED_PENDING_UNKNOWN')
        finally:release.set();thread.join(timeout=2)
        self.assertEqual(server.report()['operations'][0]['state'],'CANCELLED_UNKNOWN_EFFECTS')

    def test_scope_revocation_during_call_rejects_success(self):
        admitted=[True]
        def operation(args,ctx):admitted[0]=False;return dict(claim='PASS')
        server=MCPServer([RegisteredTool('change','Own operation.',EMPTY,operation)],[],client_id='owned',allowed_tools=['change'],authorize=lambda method,name,client:admitted[0])
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='x',version='1'))));server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        result=server.accept(dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name='change',arguments={})))
        self.assertTrue(result['result']['isError']);self.assertEqual(result['result']['structuredContent']['effects'],'UNKNOWN')
        self.assertEqual(server.report()['callbacks'],1)

    def test_paged_discovery_cursor_is_bound_and_unregistered_calls_denied(self):
        tools=[RegisteredTool('tool-'+str(i),'A declared tool.',EMPTY,lambda a,c:{}) for i in range(3)]
        server=MCPServer(tools,[],client_id='owned',allowed_tools=[t.name for t in tools],page_size=2)
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='x',version='1'))));server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        page=server.accept(dict(jsonrpc='2.0',id=2,method='tools/list'))['result'];self.assertEqual(len(page['tools']),2)
        next_page=server.accept(dict(jsonrpc='2.0',id=3,method='tools/list',params=dict(cursor=page['nextCursor'])))['result'];self.assertEqual(len(next_page['tools']),1)
        self.assertIn('error',server.accept(dict(jsonrpc='2.0',id=4,method='resources/list',params=dict(cursor=page['nextCursor']))))
        self.assertIn('error',server.accept(dict(jsonrpc='2.0',id=5,method='tools/call',params=dict(name='unknown',arguments={}))));self.assertEqual(server.report()['callbacks'],0)

    def test_oversized_callback_reply_and_private_exception_never_become_success(self):
        def secret(args,ctx):raise ValueError('PRIVATE_CANARY_DO_NOT_EXPORT')
        tools=[RegisteredTool('large','Large reply.',EMPTY,lambda a,c:dict(text='x'*3000)),RegisteredTool('failure','Private failure.',EMPTY,secret)]
        server=MCPServer(tools,[],client_id='owned',allowed_tools=['large','failure'],max_wire_bytes=1024)
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='x',version='1'))));server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        for identifier,name in enumerate(('large','failure'),2):
            result=server.accept(dict(jsonrpc='2.0',id=identifier,method='tools/call',params=dict(name=name,arguments={})))
            self.assertTrue(result['result']['isError']);self.assertNotIn('PRIVATE_CANARY',json.dumps(result))

    def test_wire_write_timeout_is_bounded_when_peer_never_reads(self):
        import os
        from arexon.cli.mcp import _write_pipe
        read_fd,write_fd=os.pipe()
        try:
            with os.fdopen(write_fd,'wb',buffering=0) as writer:
                with self.assertRaises(MCPError) as caught:_write_pipe(writer,b'x'*262144,time.monotonic()+.03)
                self.assertEqual(caught.exception.code,'TIMEOUT')
        finally:os.close(read_fd)


    def test_broken_reply_pipe_is_failure_not_clean_shutdown(self):
        p=self.child();client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['large']);client.initialize()
        p.stdout.close()
        p.stdin.write(b'{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"large","arguments":{}}}\n');p.stdin.flush()
        self.assertEqual(p.wait(timeout=3),1)

    def test_optional_host_instructions_are_bounded_and_absent_by_default(self):
        params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='x',version='1'))
        default=MCPServer([],[],client_id='owned',allowed_tools=[])
        self.assertNotIn('instructions',default.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=params))['result'])
        supplied=MCPServer([],[],client_id='owned',allowed_tools=[],instructions='Read only selected original pages.\nRespect current host permissions.')
        self.assertEqual(supplied.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=params))['result']['instructions'],'Read only selected original pages.\nRespect current host permissions.')
        with self.assertRaises(ValueError):MCPServer([],[],client_id='owned',allowed_tools=[],instructions='x'*2049)
        with self.assertRaises(ValueError):MCPServer([],[],client_id='owned',allowed_tools=[],instructions='😀'*513)

    def test_large_registry_pages_without_serializing_whole_catalog(self):
        resources=[RegisteredResource('arexon://'+('x'*2010)+str(i),'Resource '+str(i),'text/plain',lambda c:'Owned') for i in range(520)]
        server=MCPServer([],resources,client_id='owned',allowed_tools=[],allowed_resources=[r.uri for r in resources])
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='x',version='1'))));server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        result=server.accept(dict(jsonrpc='2.0',id=2,method='resources/list'))
        self.assertIn('result',result);self.assertEqual(len(result['result']['resources']),32)
        seen=[r['uri'] for r in result['result']['resources']];identifier=3
        while 'nextCursor' in result['result']:
            result=server.accept(dict(jsonrpc='2.0',id=identifier,method='resources/list',params=dict(cursor=result['result']['nextCursor'])));identifier+=1
            seen.extend(r['uri'] for r in result['result']['resources'])
        self.assertEqual(len(seen),520);self.assertEqual(len(set(seen)),520)

    def test_slow_reply_delivery_does_not_accumulate_worker_threads(self):
        sending=threading.Event();release=threading.Event()
        server=MCPServer([RegisteredTool('quick','Immediate callback.',EMPTY,lambda a,c:{})],[],client_id='owned',allowed_tools=['quick'])
        server.accept(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='x',version='1'))));server.accept(dict(jsonrpc='2.0',method='notifications/initialized'))
        def blocked_sender(reply):sending.set();release.wait(timeout=2)
        server._sender=blocked_sender
        try:
            server.accept(dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name='quick',arguments={})),defer=True)
            self.assertTrue(sending.wait(timeout=1))
            response=server.accept(dict(jsonrpc='2.0',id=3,method='tools/call',params=dict(name='quick',arguments={})),defer=True)
            self.assertIn('error',response);self.assertEqual(response['error']['message'],'BUSY');self.assertEqual(server.report()['callbacks'],1)
        finally:release.set();server.close()

    def test_explicit_cancellation_wins_before_buffered_response_acceptance(self):
        p=self.child();client=MCPStdioClient(p.stdout,p.stdin,allowed_tools=['echo']);client.initialize()
        original=client._lines.read
        def cancellation_boundary(*args,**kwargs):
            raw=original(*args,**kwargs)
            # Schedule host cancellation after real pipe bytes arrive but before
            # the client accepts the correlated result. No response is fabricated.
            client.cancel()
            return raw
        client._lines.read=cancellation_boundary
        with self.assertRaises(MCPError) as caught:client.call_tool('echo',dict(text='real response'))
        self.assertEqual(caught.exception.code,'CANCELLED');self.assertTrue(client.report()['closed'])
        self.assertEqual(client.report()['automatic_retries'],0)


if __name__=='__main__':
    if '--fixture-server' in sys.argv:
        report=serve_stdio(fixture_server(),sys.stdin.buffer,sys.stdout.buffer)
        raise SystemExit(0 if report['status']=='CLOSED' else 1)
    unittest.main()
