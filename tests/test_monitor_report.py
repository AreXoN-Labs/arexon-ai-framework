"""Registry-scoped native sessions, without loading a framework profile."""
import importlib.util
import json
import os
from datetime import date
from pathlib import Path
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / 'tools'


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


monitor, observer = load('monitor_report'), load('session_monitor')


class RegisteredMonitorTests(unittest.TestCase):
    def setUp(self):
        owned = tempfile.TemporaryDirectory()
        self.addCleanup(owned.cleanup)
        self.logs = Path(owned.name).resolve()
        self.parent = self.logs / 'workspace'
        self.child = self.parent / 'component'
        self.other = self.logs / 'inactive'
        self.projects = {'parent': self.parent, 'component': self.child, 'inactive': self.other}

    def write(self, number, cwd, *, day='2026/12/20', stamp='2026-12-20T01:00:00Z',
              source='exec', thread_source='user', parent=None, completed_items=(), additional_events=()):
        thread = '01234567-0123-4567-89ab-' + f'{number:012d}'
        folder = self.logs / day
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / ('rollout-2026-12-20T01-00-00-' + thread + '.jsonl')
        events = [
            ('session_meta', dict(id=thread, cwd=str(cwd), source=source,
                                  thread_source=thread_source, parent_thread_id=parent)),
            ('event_msg', dict(type='task_started', turn_id='turn')),
            ('event_msg', dict(type='token_count', info={'total_token_usage': dict(
                input_tokens=8, cached_input_tokens=0, output_tokens=4,
                reasoning_output_tokens=0, total_tokens=12)})),
            *additional_events,
            *(('event_msg', dict(type='item_completed', item=item)) for item in completed_items),
            ('event_msg', dict(type='task_complete', turn_id='turn', duration_ms=0)),
        ]
        path.write_text(''.join(json.dumps(dict(timestamp=stamp, type=kind, payload=payload)) + '\n'
                                for kind, payload in events))
        return thread

    def inspect(self, **args):
        return monitor.inspect_registered_logs(self.projects, log_root=self.logs, observer=observer,
                                              since=date(2026, 12, 20), until=date(2026, 12, 20), **args)

    def test_bounded_discovery_keeps_adjacent_local_dates(self):
        early = self.write(1, self.other, day='2026/12/19')
        late = self.write(2, self.other, day='2026/12/21')
        self.write(3, self.other, day='2026/12/18')
        self.write(4, self.other, day='2026/12/22')
        report = self.inspect()
        self.assertEqual({row['session'] for row in report['sessions']}, {early, late})
        self.assertEqual(report['coverage']['headers'], 2)

    def test_inactive_project_nested_roots_and_native_origins_are_visible(self):
        code = self.write(1, self.other / 'subdir')
        root = self.write(2, self.parent, source='cli')
        child = self.write(3, self.child / 'src', source='vscode')
        review = self.write(4, self.child, source={'subagent': 'review'},
                            thread_source='guardian_review', parent=child)
        self.write(5, self.parent.with_name('workspace-other'))
        report = self.inspect()
        rows = {x['session']: x for x in report['sessions']}
        self.assertEqual(set(rows), {code, root, child, review})
        self.assertEqual(rows[code]['project'], str(self.other))
        self.assertEqual(rows[child]['project'], str(self.child))
        self.assertEqual(rows[review]['role'], 'child')
        self.assertEqual(rows[code]['cached_input_tokens'], 0)
        self.assertEqual(sum(m['metrics']['total_tokens']['value'] for m in report['projects']), 36)
        self.assertEqual(report['coverage']['projects'], {
            'parent': dict(matched=1, reported=1),
            'component': dict(matched=2, reported=2),
            'inactive': dict(matched=1, reported=1),
        })
        only_parent = self.inspect(project_id='parent')
        self.assertEqual([x['session'] for x in only_parent['sessions']], [root])

    def test_arexon_use_requires_native_outcome_and_keeps_unknown_separate(self):
        def call(status, *, server='arexon_lite', is_error=False):
            return dict(type='McpToolCall', server=server, tool='arexon_support', id='call',
                        status=status, result=dict(content=[], isError=is_error))

        success = call('completed')
        success['result']['content'] = [dict(type='text', text='AreXoN Lite SMART · optional skills: python')]
        partial = dict(success, result=None)
        passed = self.write(1, self.other, completed_items=[success, success, partial])
        failed = self.write(2, self.other, completed_items=[call('completed', is_error=True)])
        unknown = self.write(3, self.other, completed_items=[call('completed', server='other')])
        conflict = self.write(4, self.other, completed_items=[success, call('failed')])
        self.write(5, self.other, source={'subagent': 'review'}, parent=passed,
                   completed_items=[call('completed')])
        pending = self.write(6, self.other, completed_items=[call('completed', server='other')],
                             additional_events=[('event_msg', dict(type='item_started', item=call('inProgress')))])
        request = self.write(7, self.other, completed_items=[call('completed', server='other')],
                             additional_events=[('response_item', dict(type='function_call', call_id='model-id',
                                                                      name='mcp__arexon_lite__arexon_support'))])
        report = self.inspect()
        rows = {row['session']: row for row in report['sessions']}
        self.assertEqual(rows[passed]['arexon_mcp_calls'], 1)
        self.assertEqual(rows[passed]['arexon_use'], 'SUCCESS_OBSERVED')
        self.assertEqual(rows[passed]['last_arexon_use'], '2026-12-20T01:00:00.000000+00:00')
        self.assertIsNone(rows[failed]['last_arexon_use'])
        self.assertIsNone(rows[conflict]['last_arexon_use'])
        self.assertIsNone(rows[unknown]['last_arexon_use'])
        self.assertEqual(rows[passed]['skills'], ['python'])
        self.assertEqual(rows[failed]['arexon_use'], 'FAILURE_OBSERVED')
        self.assertIsNone(rows[unknown]['arexon_mcp_calls'])
        self.assertEqual(rows[unknown]['arexon_use'], 'NO_CALL_OBSERVED')
        self.assertEqual(rows[conflict]['arexon_use'], 'OUTCOME_UNKNOWN')
        self.assertIsNone(rows[conflict]['skills'])
        self.assertEqual(rows[pending]['arexon_use'], 'OUTCOME_UNKNOWN')
        self.assertEqual(rows[request]['arexon_use'], 'OUTCOME_UNKNOWN')
        self.assertIsNone(rows[pending]['arexon_mcp_calls'])
        self.assertIsNone(rows[request]['arexon_mcp_calls'])
        cohorts = {row['group']: row for row in report['arexon_usage']}
        self.assertEqual(set(cohorts), {'SUCCESS_OBSERVED', 'FAILURE_OBSERVED',
                                       'NO_CALL_OBSERVED', 'OUTCOME_UNKNOWN'})
        self.assertEqual(cohorts['SUCCESS_OBSERVED']['metrics']['total_tokens']['value'], 12)
        self.assertEqual(cohorts['SUCCESS_OBSERVED']['sessions'], 1)

    def test_partial_session_retains_success_without_complete_counters(self):
        item = dict(type='McpToolCall', server='arexon_lite', tool='arexon_support', id='call',
                    status='completed', result=dict(content=[], isError=False))
        thread = self.write(1, self.other, completed_items=[item])
        path, = self.logs.glob(f'*/*/*/*{thread}.jsonl')
        with path.open('ab') as stream:
            stream.write(b'{"type":')
        report = self.inspect()
        row, = report['sessions']
        self.assertEqual(row['status'], 'PARTIAL')
        self.assertEqual(row['arexon_use'], 'SUCCESS_OBSERVED')
        self.assertEqual(row['arexon_mcp_calls'], 1)
        self.assertEqual(report['projects'][0]['metrics']['arexon_mcp_calls']['status'], 'PARTIAL')
        self.assertIsNone(row['total_tokens'])

    def test_invalid_native_usage_notification_is_scoped_to_its_log(self):
        damaged = self.write(1, self.other)
        healthy = self.write(2, self.other)
        path, = self.logs.glob(f'*/*/*/*{damaged}.jsonl')
        with path.open('ab') as stream:
            stream.write(b'{"method":"thread/tokenUsage/updated","params":null}\n')
        report = self.inspect()
        self.assertEqual([row['session'] for row in report['sessions']], [healthy])
        self.assertEqual(report['failures'], [dict(session=damaged, status='ValueError', reason='Invalid or inconsistent native token counters')])
        self.assertEqual(report['coverage']['status'], 'PARTIAL')

    def test_partial_coverage_preserves_measured_roots_and_zero(self):
        from unittest.mock import patch

        self.write(1, self.other)
        self.write(2, self.other)
        self.write(3, self.other, thread_source='guardian_review')
        with patch.object(monitor, '_MAX_LOGS', 1):
            report = self.inspect()
        self.assertEqual(report['failures'], [])
        self.assertEqual(report['scan_limits']['session_count_limit'], 2)
        root = report['projects'][0]['metrics']
        self.assertEqual(root['total_tokens'], dict(value=12, status='PARTIAL', observed=1, sessions=1))
        self.assertEqual(root['cached_input_tokens']['value'], 0)
        self.assertIn('≥ 12', monitor.render(report))
        self.assertIn('PARTIAL', monitor.render(report))

    def test_byte_budget_is_a_reading_limit(self):
        from unittest.mock import patch

        self.write(1, self.other)
        with patch.object(monitor, '_MAX_BYTES', 8):
            report = self.inspect()
        self.assertEqual(report['sessions'], [])
        self.assertEqual(report['failures'], [])
        self.assertEqual(report['scan_limits']['batch_byte_limit'], 1)

    def test_owned_version_one_projection_rebuilds(self):
        cache_path = self.logs / 'projection.json'
        cache_path.write_text(json.dumps(dict(version=1, entries={})))
        cache_path.chmod(0o600)
        projection = monitor.ProjectionCache(cache_path)
        self.assertEqual(projection.status, 'schema_refresh')
        self.write(1, self.other)
        self.inspect(cache=projection.entries)
        projection.save()
        self.assertEqual(monitor.ProjectionCache(cache_path).status,'loaded')

    def test_distinct_mcp_stages_and_outcomes(self):
        attributes = dict(server='arexon_lite', tool='arexon_support')
        events = [('response_item',dict(type='function_call',name='mcp__arexon_lite__arexon_support',call_id='req')),
                  ('response_item',dict(type='function_call',name='mcp__arexon_lite__arexon_support',call_id='req')),
                  ('event_msg',dict(type='item_started',item=dict(type='McpToolCall',id='native',**attributes)))]
        completions = [dict(type='McpToolCall',id='native',status='completed',result=dict(content=[]),**attributes),
                       dict(type='McpToolCall',id='failed',status='failed',result=dict(isError=True),**attributes)]
        self.write(1,self.other,completed_items=completions,additional_events=events)
        row, = self.inspect()['sessions']
        self.assertEqual([row[key] for key in ('arexon_mcp_requests','arexon_mcp_started','arexon_mcp_calls',
                                              'arexon_mcp_succeeded','arexon_mcp_failed')], [1,1,2,1,1])

    def test_unclassified_native_completion_does_not_certify_zero(self):
        item = dict(type='McpToolCall', id='native', server='arexon_lite', tool='arexon_support', status='unknown')
        self.write(1,self.other,completed_items=[item])
        row, = self.inspect()['sessions']
        self.assertEqual(row['arexon_mcp_calls'],1)
        self.assertEqual(row['arexon_mcp_unresolved'],1)
        self.assertIsNone(row['arexon_mcp_succeeded'])
        self.assertIsNone(row['arexon_mcp_failed'])

    def test_partial_session_requests_are_lower_bounds(self):
        request = ('response_item',dict(type='function_call',name='mcp__arexon_lite__arexon_support',call_id='req'))
        thread = self.write(1,self.other,additional_events=[request])
        path, = self.logs.glob(f'*/*/*/*{thread}.jsonl')
        with path.open('ab') as stream:
            stream.write(b'{"type":')
        report = self.inspect()
        row, = report['sessions']
        self.assertEqual(row['status'],'PARTIAL')
        metric = report['projects'][0]['metrics']['arexon_mcp_requests']
        self.assertEqual(metric,dict(value=1,status='PARTIAL',observed=1,sessions=1))

    def test_fractional_timestamp_does_not_overflow_into_next_year(self):
        extreme = self.write(1, self.other)
        healthy = self.write(2, self.other)
        path, = self.logs.glob(f'*/*/*/*{extreme}.jsonl')
        with path.open('a') as stream:
            stream.write(json.dumps(dict(timestamp='9999-12-31T23:59:59.999999Z',
                                         type='event_msg', payload=dict(type='ignored'))) + '\n')
        rows = {r['session']: r for r in self.inspect()['sessions']}
        self.assertEqual(set(rows), {extreme, healthy})
        self.assertEqual(rows[extreme]['last_activity'], '9999-12-31T23:59:59+00:00')

    def test_utc_window_handles_neighbor_directory_and_reports_empty_scope(self):
        thread = self.write(1, self.parent, day='2026/12/19')
        self.write(2, self.parent, stamp='2026-12-21T00:00:00Z')
        report = self.inspect()
        self.assertEqual([x['session'] for x in report['sessions']], [thread])
        self.assertEqual(report['coverage']['projects']['inactive'], dict(matched=0, reported=0))

    def test_duplicate_identity_is_withheld_and_budget_omissions_are_visible(self):
        from unittest.mock import patch
        original = self.write(1, self.parent)
        self.write(1, self.parent, day='2026/12/19')
        self.write(2, self.parent)
        self.write(3, self.other)
        with patch.object(monitor, '_MAX_LOGS', 1):
            report = self.inspect()
        self.assertEqual(len(report['sessions']), 1)
        self.assertEqual({row['status'] for row in report['failures']}, {'DUPLICATE_SESSION_ID'})
        self.assertEqual(report['scan_limits']['session_count_limit'], 1)
        self.assertNotIn(original, [row['session'] for row in report['sessions']])
        self.assertEqual(sum(p['matched'] for p in report['coverage']['projects'].values()), 3)
        self.assertEqual(report['coverage']['status'], 'PARTIAL')

    def test_coverage_inventory_leaves_session_bodies_unread(self):
        from unittest.mock import patch
        self.write(1, self.other)
        self.write(2, self.other.with_name('outside'))
        header_bytes = 0
        for path in self.logs.glob('*/*/*/rollout-*.jsonl'):
            with path.open('rb') as f:
                header_bytes += len(f.readline())
        with (patch.object(observer, '_observe_descriptor', side_effect=AssertionError('Session body opened')),
              patch.object(os, 'read', wraps=os.read) as physical_reads):
            report = self.inspect(headers_only=True)
        self.assertEqual(physical_reads.call_count, header_bytes)
        self.assertTrue(all(call.args[1] == 1 for call in physical_reads.call_args_list))
        self.assertEqual(report['coverage']['projects']['inactive'], dict(matched=1, reported=0))
        self.assertTrue(report['coverage']['headers_only'])
        self.assertEqual(report['bytes_read_budget_used'], 0)
        self.assertEqual(report['sessions'], [])

    def test_explicit_child_and_earlier_body_timestamp_cannot_change_narrow_totals(self):
        root = self.write(1, self.parent)
        child = self.write(2, self.parent, thread_source='subagent')
        path, = self.logs.glob(f'*/*/*/*{root}.jsonl')
        lines = path.read_text().splitlines()
        event = json.loads(lines[1])
        event['timestamp'] = '2026-12-19T23:59:59Z'
        lines[1] = json.dumps(event)
        path.write_text('\n'.join(lines)+'\n')
        report = self.inspect()
        rows = {x['session']: x for x in report['sessions']}
        self.assertEqual(rows[root]['day'], '2026-12-20')
        self.assertEqual(rows[child]['role'], 'child')
        self.assertEqual(report['projects'][0]['metrics']['total_tokens']['value'], 12)
        explicit = monitor.inspect_logs([path], log_root=self.logs, observer=observer,
                                        since=date(2026, 12, 20), until=date(2026, 12, 20))
        self.assertEqual([row['session'] for row in explicit['sessions']], [root])

    def test_unknown_roles_leave_aggregates_uncertain(self):
        self.write(1, self.parent)
        path = self.logs / '2026/12/20'
        unknown = self.write(2, self.parent, source='future', thread_source='future')
        file, = path.glob(f'*{unknown}.jsonl')
        lines = file.read_text().splitlines()
        meta=json.loads(lines[0])
        del meta['payload']['parent_thread_id']
        lines[0]=json.dumps(meta)
        file.write_text('\n'.join(lines)+'\n')
        report = self.inspect()
        self.assertEqual(report['coverage']['status'], 'PARTIAL')
        self.assertEqual(report['coverage']['unknown_roles'], 1)
        self.assertNotIn(str(self.parent), report['scanned_projects'])
        metric = report['projects'][0]['metrics']['total_tokens']
        self.assertEqual(metric, dict(value=12, status='PARTIAL', observed=1, sessions=1))

    def test_scope_is_revalidated_before_reading_session_body(self):
        from unittest.mock import patch
        thread = self.write(1, self.parent)
        path, = self.logs.glob('*/*/*/rollout-*.jsonl')
        native_open = observer._open_beneath
        openings = 0

        def replace_before_open(root, relative):
            nonlocal openings
            openings += 1
            if openings == 2:
                self.write(1, self.parent.with_name('unregistered'))
                self.assertTrue(path.is_file())
            return native_open(root, relative)

        with patch.object(observer, '_open_beneath', side_effect=replace_before_open):
            report = self.inspect()
        self.assertEqual(report['sessions'], [])
        self.assertEqual(report['failures'], [dict(session=thread, status='ValueError', reason='Session changed during capture')])
        self.assertEqual(report['coverage']['status'], 'PARTIAL')

    def test_pi_projections_preserve_native_scope_and_exclude_message_text(self):
        support = 'AreXoN Lite LIGHT · optional skills: none\nPRIVATE_PACKET_ść'
        private = 'PRIVATE_SOURCE_SENTINEL'
        duration = dict(secs=0,nanos=78000000)
        meta = {'io.github.arexon-labs/performance-v1':dict(mode='LIGHT',
                handler=dict(secs=0,nanos=31000000), context_preparation=dict(secs=0,nanos=24000000),
                selected_resources=['rule-synthetic'])}
        item = dict(type='McpToolCall',server='arexon_lite',tool='arexon_support',id='support',
                    status='completed',duration=duration,arguments=dict(task=private,sources=['fixture.md']),
                    result=dict(content=[dict(type='text',text=support)],_meta=meta))
        memory = dict(type='McpToolCall',server='arexon_lite',tool='arexon_memory',id='memory',
                      status='completed',duration=dict(secs=0,nanos=17000000),
                      arguments=dict(operation='recall_many',entry_ids=[private]),
                      result=dict(content=[dict(type='text',text=private)]))
        other = dict(item,server='other-private-server',id='other')
        self.write(1,self.parent,additional_events=[
            ('event_msg',dict(type='item_completed',turn_id='turn',item=call))
            for call in (item,item,memory,other)
        ] + [('event_msg',dict(type='task_complete',turn_id='turn',duration_ms=0,time_to_first_token_ms=0))])
        cache={}
        report=self.inspect(cache=cache)
        row,=report['sessions']
        self.assertEqual((row['mcp_wall_ms'],row['native_mcp_completions'],row['native_mcp_wall_ms']),(95,3,173))
        self.assertEqual(row['context_preparation_ms'],24)
        self.assertEqual(row['support_text_bytes'],len(support.encode()))
        self.assertEqual(row['missing']['framework_handler_ms'],'no_handler_time')
        self.assertEqual((row['input_tokens'],row['reasoning_output_tokens']),(8,0))
        self.assertEqual(row['missing']['model_wall_ms'],'no_model_time')
        self.assertEqual(row['task_observations'],[dict(turn='turn',outcome='completed',task_wall_ms=0,first_token_ms=0)])
        self.assertEqual(row['mcp_observations'][0]['selected_resources'],['rule-synthetic'])
        self.assertEqual(row['mcp_observations'][1]['memory_operation'],'recall_many')
        for data in (json.dumps(report),json.dumps(cache),monitor.render(report)):
            for marker in ('PRIVATE_PACKET','PRIVATE_SOURCE_SENTINEL','other-private-server'):
                self.assertNotIn(marker,data)

    def test_incremental_refresh_reuses_only_unchanged_files(self):
        first=self.write(1,self.parent)
        self.write(2,self.child)
        path,=self.logs.glob(f'*/*/*/*{first}.jsonl')
        from unittest.mock import patch
        cache={}
        cold=self.inspect(cache=cache)
        with patch.object(observer,'read_native_header',side_effect=AssertionError('unexpected read')):
            warm=self.inspect(cache=cache)
        self.assertEqual(cold['sessions'],warm['sessions'])
        self.assertEqual(warm['collection'],dict(header_hits=2,session_hits=2,body_snapshots=0))
        with path.open('ab') as out:
            out.write(b'{"type":')
        changed=self.inspect(cache=cache)
        self.assertEqual(changed['collection'],dict(header_hits=1,session_hits=1,body_snapshots=1))
        row=next(row for row in changed['sessions'] if row['session']==first)
        self.assertIsNone(row['total_tokens'])
        self.assertEqual(row['recorded_partial_usage']['total_tokens'],12)
        self.assertEqual(row['missing']['total_tokens'],'incomplete_snapshot')
        fresh=self.inspect()
        self.assertEqual(changed['sessions'],fresh['sessions'])
        path.unlink()
        self.write(1,self.other)
        rotated=self.inspect(cache=cache)
        self.assertEqual(rotated['sessions'],self.inspect()['sessions'])
        self.assertEqual(next(row['project'] for row in rotated['sessions'] if row['session']==first),str(self.other))

    def test_corrupt_projection_falls_back_to_native_records(self):
        self.write(1,self.parent)
        cache={}
        cold=self.inspect(cache=cache)
        for key,value in list(cache.items()):
            if isinstance(value,list):
                cache[key]=['not an ISO time',value[1],value[2]]
            else:
                value=dict(value,total_tokens='untrusted',extra='private-cache-payload')
                cache[key]=value
        rebuilt=self.inspect(cache=cache)
        self.assertEqual(rebuilt['sessions'],cold['sessions'])
        self.assertEqual(rebuilt['collection']['session_hits'],0)
        self.assertNotIn('private-cache-payload',monitor.render(rebuilt))

    def test_native_mcp_zero_requires_a_supported_stream(self):
        thread=self.write(1,self.parent,completed_items=[
            dict(type='McpToolCall',server='example',duration=dict(secs=1,nanos=5))])
        path,=self.logs.glob(f'*/*/*/*{thread}.jsonl')
        self.assertIsNone(self.inspect()['sessions'][0]['native_mcp_completions'])
        self.assertIsNone(observer.observe_file(path,thread)['native_mcp_completions'])

    def test_negative_header_cache_reuses_only_current_registry_and_discards_unrelated_path(self):
        from unittest.mock import patch
        outside=self.logs/'unregistered-private-project'
        thread=self.write(1,outside)
        cache={}
        cold=self.inspect(cache=cache)
        self.assertNotIn(str(outside),json.dumps(cache))
        self.assertEqual(cold['coverage']['unmatched_header_cache_hits'],0)
        with patch.object(observer,'read_native_header',side_effect=AssertionError('unexpected header reread')):
            warm=self.inspect(cache=cache)
        self.assertEqual(warm['coverage']['unmatched_header_cache_hits'],1)
        self.assertEqual(cold['sessions'],warm['sessions'])
        self.assertEqual(cold['coverage']['projects'],warm['coverage']['projects'])
        self.projects['new']=outside
        registered=self.inspect(cache=cache)
        self.assertEqual(registered['coverage']['unmatched_header_cache_hits'],0)
        self.assertEqual([row['session'] for row in registered['sessions']],[thread])
        self.assertEqual(registered['coverage']['projects']['new'],dict(matched=1,reported=1))

    def test_cached_unregistered_header_still_participates_in_duplicate_detection(self):
        thread=self.write(1,self.parent)
        self.write(1,self.logs/'unregistered',day='2026/12/21')
        cache={}
        cold=self.inspect(cache=cache)
        warm=self.inspect(cache=cache)
        self.assertEqual(cold['failures'],[dict(session=thread,status='DUPLICATE_SESSION_ID')])
        self.assertEqual(warm['failures'],cold['failures'])
        self.assertFalse(warm['sessions'])
        self.assertEqual(warm['coverage']['unmatched_header_cache_hits'],1)

    def test_cache_is_private_and_never_replaces_unrelated_file(self):
        cache_path=self.logs/'projection.json'
        projection=monitor.ProjectionCache(cache_path)
        self.write(1,self.parent)
        self.inspect(cache=projection.entries)
        projection.save()
        self.assertEqual(cache_path.stat().st_mode & 0o777,0o600)
        loaded=monitor.ProjectionCache(cache_path)
        self.assertEqual(self.inspect(cache=loaded.entries)['collection']['session_hits'],1)
        unrelated=self.logs/'unrelated'
        unrelated.write_text('leave intact')
        link=self.logs/'unsafe'
        link.symlink_to(unrelated)
        monitor.ProjectionCache(link).save()
        self.assertEqual(unrelated.read_text(),'leave intact')
        self.assertTrue(link.is_symlink())
        competing=self.logs/'new-cache'
        empty=monitor.ProjectionCache(competing)
        competing.write_text('written concurrently')
        empty.save()
        self.assertEqual(competing.read_text(),'written concurrently')

    def test_compressed_native_archives_make_coverage_partial(self):
        thread=self.write(1,self.parent)
        dated,=self.logs.glob(f'*/*/*/*{thread}.jsonl')
        compressed=self.logs/(dated.name+'.zst')
        compressed.write_bytes(b'body intentionally outside parser scope')
        dated.with_suffix('.jsonl.zst').write_bytes(b'dated compressed native record')
        dated.unlink()
        for headers_only in (True,False):
            report=self.inspect(headers_only=headers_only)
            self.assertEqual(report['coverage']['status'],'PARTIAL')
            self.assertEqual(report['coverage']['compressed_native_archives'],2)
            self.assertFalse(report['scanned_projects'])
        for bounds in ({},dict(since=date(2026,1,1),until=date(2026,12,30))):
            broad=monitor.inspect_registered_logs(self.projects,log_root=self.logs,observer=observer,**bounds)
            self.assertEqual(broad['coverage']['compressed_native_archives'],2)
            self.assertEqual(broad['coverage']['status'],'PARTIAL')

    def test_flat_archives_have_header_scope_and_do_not_mix_duplicates(self):
        thread=self.write(1,self.parent)
        dated,=self.logs.glob(f'*/*/*/*{thread}.jsonl')
        archived=self.logs/dated.name
        archived.write_bytes(dated.read_bytes())
        report=self.inspect()
        self.assertFalse(report['sessions'])
        self.assertEqual(report['failures'],[dict(session=thread,status='DUPLICATE_SESSION_ID')])
        dated.unlink()
        self.assertEqual(self.inspect()['sessions'][0]['session'],thread)


if __name__ == '__main__':
    unittest.main()
