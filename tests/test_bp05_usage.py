"""Wire-shaped accounting boundaries; these fixtures are not real model usage."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.contracts.validation import ContractError,canonical
from arexon.performance import PerformanceMonitor


def event(n=0, *, thread='t1', turn='turn1'):
    counts=dict(inputTokens=100+n,outputTokens=20+n,cachedInputTokens=50+n,
                reasoningOutputTokens=10,totalTokens=120+2*n)
    return canonical(dict(method='thread/tokenUsage/updated',params=dict(threadId=thread,
        turnId=turn,tokenUsage=dict(total=counts,last=counts,modelContextWindow=None))))


class UsageTests(unittest.TestCase):
    def window(self):
        from arexon.performance.usage import UsageWindow
        return UsageWindow('t1',event())

    def test_cumulative_deltas_not_snapshot_sums_and_cache_is_not_added_to_input(self):
        w=self.window();w.accept(event(10));w.accept(event(10));w.accept(event(30,turn='turn2'))
        r=w.report();self.assertEqual(r['delta']['inputTokens'],30)
        self.assertEqual(r['delta']['outputTokens'],30);self.assertEqual(r['delta']['cachedInputTokens'],30)
        self.assertEqual(r['delta']['totalTokens'],60)
        self.assertEqual(r['comparison_qualification'],'NOT_QUALIFIED')
        self.assertEqual(r['source_authenticity'],'UNVERIFIED')
        self.assertEqual(r['cache_write_delta'],'UNAVAILABLE')

    def test_monitor_keeps_native_tokens_unavailable_with_supplied_wire_data(self):
        w=self.window();w.accept(event(10));m=PerformanceMonitor();m.attach_usage(w)
        r=m.report();self.assertEqual(r['tokens']['status'],'UNAVAILABLE')
        self.assertIsNone(r['tokens']['native_input_tokens'])
        self.assertEqual(r['supplied_client_usage']['delta']['inputTokens'],10)
        r['supplied_client_usage']['delta']['inputTokens']=999
        self.assertEqual(m.report()['supplied_client_usage']['delta']['inputTokens'],10)

    def test_no_end_event_is_incomplete_not_zero_usage(self):
        r=self.window().report();self.assertIsNone(r['delta'])
        self.assertEqual(r['status'],'INCOMPLETE')

    def test_foreign_thread_counter_reset_and_invalid_frames_invalidate_window(self):
        for raw in (event(10,thread='foreign'), event(-1), b'{"method":1,"method":2}', b' '*65537):
            w=self.window()
            with self.assertRaises(ContractError):w.accept(raw)
            self.assertEqual(w.report()['status'],'INVALIDATED')
            with self.assertRaises(ContractError):w.accept(event(20))

    def test_boolean_negative_unknown_and_impossible_subset_counts_reject(self):
        import json
        for key,value in (('inputTokens',True),('outputTokens',-1),('cachedInputTokens',1000),('unknown',1)):
            raw=json.loads(event());raw['params']['tokenUsage']['total'][key]=value
            with self.assertRaises(ContractError):self.window().accept(canonical(raw))

    def test_bounded_samples_and_no_pickle_or_arbitrary_callback(self):
        from arexon.performance.usage import UsageWindow
        w=UsageWindow('t1',event(),sample_limit=1);w.accept(event(1))
        with self.assertRaises(ContractError):w.accept(event(2))
        with self.assertRaises(TypeError):w.__reduce__()
        with self.assertRaises(ContractError):PerformanceMonitor().attach_usage(object())


if __name__ == '__main__':unittest.main()
