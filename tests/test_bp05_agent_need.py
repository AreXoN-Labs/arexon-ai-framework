"""Need-based agent admission and decision reuse, never live delegation."""
import copy
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tests'))
from arexon.cli.semantic import SelectionSession
from arexon.contracts.validation import ContractError,identity
from test_bp05_semantic import setup,proposal


def case():
    old,p,s=setup()
    session=SelectionSession(old._contracts,p,old._stages,agent_policy='NEED_BASED',decision_scope='test-model-high:epoch1')
    q=proposal(session,p);agent=p['catalog']['agents'][0]
    q['stages'][0]['requirements'][0]['agent_ids']=[agent['record_id']]
    q['stages'][0]['agent_needs']=[dict(agent_id=agent['record_id'],decision='OMIT',need='NONE',
        evidence='Write a Python function',specialty='',expected_output='',
        why_agent='The selected skill is sufficient for the current stage.',confidence='HIGH')]
    return session,p,s,q


class AgentNeedTests(unittest.TestCase):
    def test_omit_optional_agent_keeps_all_skills_and_required_sources(self):
        session,p,s,q=case();r=session.propose(q)
        self.assertEqual(r['stage_selection'][0]['agent_ids'],[])
        self.assertEqual(r['stage_selection'][0]['skill_ids'],[p['catalog']['skills'][0]['record_id']])
        self.assertEqual(r['stage_selection'][0]['withheld_agent_ids'],q['stages'][0]['requirements'][0]['agent_ids'])
        self.assertEqual(session.prepare(s)[0].client_metadata()['selected_agents'],0)

    def test_agent_need_cannot_be_omitted_or_invent_permissions(self):
        session,p,s,q=case()
        for mutate in (lambda x:x['stages'][0].pop('agent_needs'),
                       lambda x:x['stages'][0]['agent_needs'].clear(),
                       lambda x:x['stages'][0]['agent_needs'][0].update(permission='approved'),
                       lambda x:x['stages'][0]['agent_needs'][0].update(evidence='not in task')):
            bad=copy.deepcopy(q);mutate(bad)
            with self.assertRaises(ContractError):session.propose(bad)

    def test_use_requires_specialty_output_and_nonduplicative_value(self):
        session,p,s,q=case();need=q['stages'][0]['agent_needs'][0]
        need.update(decision='USE',need='INDEPENDENT_REVIEW',specialty=p['catalog']['agents'][0]['role'],
                    expected_output='Independent correctness findings',why_agent='A separate reviewer checks the implementation.')
        self.assertEqual(len(session.propose(q)['stage_selection'][0]['agent_ids']),1)
        for key in ('specialty','expected_output','why_agent'):
            fresh,_,_,bad=case();bad['stages'][0]['agent_needs'][0]=dict(need);bad['stages'][0]['agent_needs'][0][key]=''
            with self.assertRaises(ContractError):fresh.propose(bad)

    def test_uncertain_agent_blocks_preparation_without_dropping_skills(self):
        session,p,s,q=case();q['stages'][0]['agent_needs'][0].update(decision='UNRESOLVED',need='NONE',confidence='LOW')
        r=session.propose(q);self.assertEqual(r['status'],'REVIEW_REQUIRED')
        self.assertEqual(len(r['stage_selection'][0]['skill_ids']),1)
        with self.assertRaises(ContractError):session.prepare(s)

    def test_host_required_agent_survives_omit(self):
        session,p,s,q=case();agent=p['catalog']['agents'][0]['record_id']
        required=SelectionSession(session._contracts,p,session._stages,agent_policy='NEED_BASED',required_agent_ids=[agent])
        q['snapshot_digest']=required.snapshot_digest
        self.assertEqual(required.propose(q)['stage_selection'][0]['agent_ids'],[agent])

    def test_withheld_actor_only_transitive_skills_survive_without_explicit_roots(self):
        session,p,s,q=case();base=p['catalog']['skills'][0]
        middle=copy.deepcopy(base);middle.update(record_id='skl-'+'d'*32,name='middle',dependencies=[base['record_id']])
        outer=copy.deepcopy(base);outer.update(record_id='skl-'+'e'*32,name='outer',dependencies=[middle['record_id']])
        p['catalog']['skills'] += [middle,outer];p['catalog']['agents'][0]['skill_ids']=[outer['record_id']]
        fresh=SelectionSession(session._contracts,p,session._stages,agent_policy='NEED_BASED')
        q['snapshot_digest']=fresh.snapshot_digest;q['stages'][0]['requirements'][0]['skill_ids']=[]
        r=fresh.propose(q);self.assertEqual(set(r['stage_selection'][0]['skill_ids']),{x['record_id'] for x in p['catalog']['skills']})
        host,_=fresh.prepare(s);self.assertEqual(host.client_metadata()['selected_skills'],3)
        self.assertEqual(host.client_metadata()['selected_agents'],0)

    def test_decision_cache_revalidates_current_snapshot_and_does_not_grant_delivery(self):
        from arexon.cli.decisions import DecisionCache
        a,p,s,q=case();a.propose(q);cache=DecisionCache(capacity=1);cache.remember(a)
        b,_,_,_=case();self.assertEqual(cache.reuse(b)['status'],'READY_FOR_PREPARATION')
        with self.assertRaises(ContractError):b.current_host()
        self.assertEqual(cache.report()['HIT'],1)
        changed=SelectionSession(a._contracts,p,[dict(stage_id='implement',query='A different task')],agent_policy='NEED_BASED',decision_scope='test-model-high:epoch1')
        self.assertIsNone(cache.reuse(changed));self.assertEqual(cache.report()['MISS'],1)

    def test_selected_agent_cannot_be_withdrawn_in_an_additive_round(self):
        session,p,s,q=case();need=q['stages'][0]['agent_needs'][0]
        need.update(decision='USE',need='SPECIALIST',specialty=p['catalog']['agents'][0]['role'],expected_output='A specialist result')
        r=session.propose(q);q.update(revision=2,parent_digest=r['proposal_digest'])
        need.update(decision='OMIT',need='NONE',specialty='',expected_output='')
        with self.assertRaises(ContractError):session.propose(q)

    def test_cache_invalidates_task_source_policy_model_and_protocol(self):
        from arexon.cli.decisions import DecisionCache
        from unittest.mock import patch
        a,p,s,q=case();a.propose(q);cache=DecisionCache();cache.remember(a)
        variants=[dict(decision_scope='another-model:high:epoch1'),dict(allowed_actions=[]),dict(agent_policy='LEGACY')]
        for variant in variants:
            args=dict(agent_policy='NEED_BASED',decision_scope='test-model-high:epoch1');args.update(variant)
            other=SelectionSession(a._contracts,p,a._stages,**args);self.assertIsNone(cache.reuse(other))
        # Source/catalog revision changes are conservatively part of the full snapshot,
        # even when instruction text has not been loaded yet.
        changed=copy.deepcopy(p);changed['catalog']['skills'][0]['description']='Changed guidance description'
        other=SelectionSession(a._contracts,changed,a._stages,agent_policy='NEED_BASED',decision_scope='test-model-high:epoch1')
        self.assertIsNone(cache.reuse(other))
        with patch('arexon.cli.semantic.PROTOCOL_VERSION','next-protocol'):
            other=SelectionSession(a._contracts,p,a._stages,agent_policy='NEED_BASED',decision_scope='test-model-high:epoch1')
            self.assertIsNone(cache.reuse(other))

    def test_cache_is_bounded_copies_data_and_rejects_tampering(self):
        from arexon.cli.decisions import DecisionCache
        cache=DecisionCache(capacity=1);a,p,s,q=case();a.propose(q);cache.remember(a)
        q['stages'].clear();b,_,_,_=case();self.assertIsNotNone(cache.reuse(b))
        cache._entries[a.snapshot_digest][0]['proposal']['stages'].clear()
        fresh,_,_,_=case()
        with self.assertRaises(ContractError):cache.reuse(fresh)
        self.assertEqual(cache.report()['REJECTED'],1);self.assertEqual(cache.report()['entries'],0)
        cache.remember(a)
        other=SelectionSession(a._contracts,p,a._stages,agent_policy='NEED_BASED',decision_scope='another-epoch')
        raw=proposal(other,p);raw['stages'][0]['agent_needs']=[];other.propose(raw);cache.remember(other)
        self.assertEqual(cache.report()['EVICTED'],1);self.assertIsNone(cache.reuse(a))

    def test_uncertain_or_unscoped_decisions_cannot_be_cached(self):
        from arexon.cli.decisions import DecisionCache
        a,p,s,q=case();q['stages'][0]['agent_needs'][0]['confidence']='LOW';a.propose(q)
        with self.assertRaises(ContractError):DecisionCache().remember(a)
        b,_,_=setup();b.propose(proposal(b,p))
        with self.assertRaises(ContractError):DecisionCache().remember(b)

    def test_index_marks_shortened_descriptions_and_detail_is_snapshot_bound(self):
        old,p,s=setup();agent=p['catalog']['agents'][0];summary=dict(record_id=agent['record_id'],metadata_digest=identity(agent),description='original description '*100)
        session=SelectionSession(old._contracts,p,old._stages,summaries=[summary])
        index=session.catalog_page(view='INDEX');row=next(e for e in index['entries'] if e['record_id']==agent['record_id'])
        self.assertFalse(row['description_complete']);self.assertEqual(len(row['description']),160)
        detail=session.catalog_details([agent['record_id']],expected_snapshot=session.snapshot_digest)
        self.assertEqual(detail['entries'][0]['description'],summary['description'])
        with self.assertRaises(ContractError):session.catalog_details([agent['record_id']],expected_snapshot='stale')


if __name__=='__main__':unittest.main()
