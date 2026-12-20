"""Hybrid-to-existing-CLI composition; no runtime discovery or native client."""
import copy
import io
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from arexon.cli import result_for
from arexon.contracts.validation import ContractError,canonical
from test_bp05_scope_selection import scoped


class PreparedCLITests(unittest.TestCase):
    def setup_adapter(self):
        from arexon.cli.prepared import HybridCLIHost
        a,p,s,q=scoped();a.propose(q);host,receipt=a.prepare(s)
        return HybridCLIHost(a,p,receipt),a,p,s,q,host

    def test_existing_task_context_and_page_routes_keep_hybrid_role_and_original_bytes(self):
        adapter,a,p,s,q,host=self.setup_adapter()
        for args in (['task','show','--id',p['task']['record_id'],'--input','-'],
                     ['context','show','--id',p['context_id'],'--input','-']):
            value,_=result_for(args,None,workflow_host=adapter,workflow_stream=io.BytesIO(canonical(p)))
            self.assertEqual(value['exit_code'],0)
        meta=host.client_metadata();ins=next(r for r in meta['records'] if r['record_type']=='Instruction')
        chunks=[]
        for ordinal in range(ins['page_count']):
            value,_=adapter.run(['read','page','--input','-','--instruction',ins['record_id'],
                '--ordinal',str(ordinal),'--expected-plan',ins['plan_digest']],io.BytesIO(canonical(p)))
            self.assertEqual(value['exit_code'],0);chunks.append(value['page']['text'].encode())
        self.assertEqual(b''.join(chunks),s[ins['source_id']])
        self.assertEqual(host.client_metadata()['selected_agents'],1)
        self.assertEqual(meta['client_delivery'],'UNKNOWN')

    def test_changed_input_or_forged_preparation_pin_cannot_rebind_adapter(self):
        from arexon.cli.prepared import HybridCLIHost
        adapter,a,p,s,q,host=self.setup_adapter();bad=copy.deepcopy(p);bad['context_id']='ctx-'+'f'*32
        with self.assertRaises(ContractError):adapter.run(['context','plan','--input','-'],io.BytesIO(canonical(bad)))
        with self.assertRaises(ContractError):HybridCLIHost(a,p,dict(context_plan_digest='sha256:'+'0'*64))

    def test_projection_cannot_hide_changes_to_the_original_session_packet(self):
        from arexon.cli.prepared import HybridCLIHost
        a,p,s,q=scoped();a.propose(q);_,receipt=a.prepare(s)
        for change in ('shape','roots','mandatory'):
            bad=copy.deepcopy(p)
            if change=='shape':
                bad['requirements']={k:bad['requirements'][k] for k in ('actions','agent_sources')}
            elif change=='roots':bad['requirements']['skill_ids']=[bad['catalog']['skills'][0]['record_id']]
            else:bad['instructions'][0]['mandatory']=not bad['instructions'][0]['mandatory']
            with self.assertRaises(ContractError):HybridCLIHost(a,bad,receipt)

    def test_rejected_new_proposal_or_changed_source_invalidates_current_bridge(self):
        for change in ('proposal','source'):
            adapter,a,p,s,q,host=self.setup_adapter()
            if change=='proposal':
                with self.assertRaises(ContractError):a.propose({})
            else:host.replace_sources({})
            with self.assertRaises(ContractError):adapter.run(['context','plan','--input','-'],io.BytesIO(canonical(p)))

    def test_caller_mutation_and_pickle_do_not_change_prepared_scope(self):
        adapter,a,p,s,q,host=self.setup_adapter();original=canonical(p);p['context_id']='ctx-'+'f'*32
        value,_=adapter.run(['context','plan','--input','-'],io.BytesIO(original))
        self.assertEqual(value['exit_code'],0)
        with self.assertRaises(TypeError):adapter.__reduce__()


if __name__=='__main__':unittest.main()
