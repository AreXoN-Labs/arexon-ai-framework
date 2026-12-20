"""Required role guidance is separate from optional engagement; scope is explicit."""
import copy
import hashlib
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tests'))
from arexon.cli.semantic import SelectionSession
from arexon.contracts.validation import ContractError,identity,canonical
from test_bp05_agent_need import case


def scoped():
    old,p,s,q=case();a=SelectionSession(old._contracts,p,old._stages,agent_policy='SCOPE_BASED',decision_scope='test:scope:v1')
    q['snapshot_digest']=a.snapshot_digest;row=q['stages'][0];skill=p['catalog']['skills'][0]
    row['skill_needs']=[dict(skill_id=skill['record_id'],decision='USE',evidence='Write a Python function',
        specialty=skill['description'],reason='Direct implementation guidance',confidence='HIGH')]
    agent=p['catalog']['agents'][0]
    row['required_guidance']=[dict(agent_id=agent['record_id'],evidence='verify the result',specialty=agent['role'],
        expected_output='A scoped review contract',reason='Reviewer instructions are needed to define the review gate, even without engaging the reviewer now.')]
    return a,p,s,q


class ScopeSelectionTests(unittest.TestCase):
    def test_required_role_body_survives_engagement_omit(self):
        a,p,s,q=scoped();r=a.propose(q)['stage_selection'][0]
        self.assertEqual(r['agent_ids'],[p['catalog']['agents'][0]['record_id']])
        self.assertEqual(r['engagement_candidate_agent_ids'],[])
        self.assertEqual(r['guidance_only_agent_ids'],r['agent_ids'])
        host,receipt=a.prepare(s);self.assertEqual(host.client_metadata()['selected_agents'],1)
        self.assertEqual(receipt['authority'],'NOT_ADMITTED')

    def test_distinct_nonmandatory_role_body_is_delivered_only_when_required(self):
        old,p,s,q=scoped();raw=b'REVIEW_GUIDANCE_ONLY_CANARY'
        source=copy.deepcopy(p['catalog']['sources'][0])
        source.update(record_id='src-'+'b'*32,locator='role-only.md',digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
        p['catalog']['sources'].append(source);p['subjects'].append(copy.deepcopy(source));p['task']['source_ids'].append(source['record_id'])
        p['acceptance']['source_set_digest']=identity([{k:r[k] for k in ('record_id','revision','digest')} for r in sorted(p['catalog']['sources'],key=lambda x:x['record_id'])])
        criteria=next(r for r in p['subjects'] if r['record_id']==p['task']['acceptance_artifact_id'])
        criteria.update(digest=identity(p['acceptance']),byte_length=len(canonical(p['acceptance'])))
        extension=p['catalog']['extensions'][0]
        extension['resources'].append(dict(path=source['locator'],digest=source['digest'],byte_length=len(raw),kind='GUIDANCE'))
        artifact=next(r for r in p['catalog']['artifacts'] if r['record_id']==extension['artifact_id'])
        artifact.update(digest=identity(extension),byte_length=len(canonical(extension)))
        p['requirements']['agent_sources'][p['catalog']['agents'][0]['record_id']]=[source['record_id']]
        p['instructions'].append(dict(source_id=source['record_id'],instruction_id='ins-'+'b'*32,artifact_id='art-'+'b'*32,mandatory=False,page_bytes=1024))
        s[source['record_id']]=raw;self.assertFalse(p['instructions'][-1]['mandatory'])
        for required in (True,False):
            a=SelectionSession(old._contracts,p,old._stages,agent_policy='SCOPE_BASED');proposal=copy.deepcopy(q);proposal['snapshot_digest']=a.snapshot_digest
            if not required:proposal['stages'][0]['required_guidance']=[]
            result=a.propose(proposal);host,_=a.prepare(s);meta=host.client_metadata()
            packet=host.client_packet(expected_plan=meta['plan_digest'],current_scope=meta['scope_key'])
            frames=list(packet.iter_pages(expected_plan=meta['plan_digest'],current_scope=meta['scope_key']))
            self.assertEqual(any(f['source_id']==source['record_id'] for f in frames),required)
            if required:self.assertEqual(b''.join(f['text'].encode() for f in frames if f['source_id']==source['record_id']),raw)
            self.assertEqual(result['stage_selection'][0]['engagement_candidate_agent_ids'],[])

    def test_out_of_scope_optional_skill_is_not_a_direct_root(self):
        a,p,s,q=scoped();extra=copy.deepcopy(p['catalog']['skills'][0]);extra.update(record_id='skl-'+'e'*32,name='optional-guide',description='A different document purpose')
        p['catalog']['skills'].append(extra);b=SelectionSession(a._contracts,p,a._stages,agent_policy='SCOPE_BASED')
        q['snapshot_digest']=b.snapshot_digest;row=q['stages'][0];row['requirements'][0]['skill_ids'].append(extra['record_id'])
        row['skill_needs'].append(dict(skill_id=extra['record_id'],decision='OMIT',evidence='Write a Python function',specialty='',reason='Its artifact purpose is outside this stage.',confidence='HIGH'))
        r=b.propose(q)['stage_selection'][0];self.assertNotIn(extra['record_id'],r['skill_ids']);self.assertIn(extra['record_id'],r['withheld_skill_ids'])
        self.assertEqual(len(b.prepare(s)[0].client_metadata()['sources']),1)

    def test_missing_or_unproven_scope_never_silently_prepares(self):
        a,p,s,q=scoped()
        for mutate in (lambda r:r.pop('skill_needs'),lambda r:r['skill_needs'].clear(),
                       lambda r:r['required_guidance'][0].update(specialty='invented specialty'),
                       lambda r:r['skill_needs'][0].update(permission='approved')):
            bad=copy.deepcopy(q);mutate(bad['stages'][0])
            with self.assertRaises(ContractError):a.propose(bad)

    def test_uncertain_optional_skill_blocks_instead_of_trimming_required_information(self):
        a,p,s,q=scoped();q['stages'][0]['skill_needs'][0].update(decision='UNRESOLVED',specialty='',confidence='LOW')
        self.assertEqual(a.propose(q)['status'],'REVIEW_REQUIRED')
        with self.assertRaises(ContractError):a.prepare(s)

    def test_required_guidance_cannot_be_removed_in_additive_revision(self):
        a,p,s,q=scoped();r=a.propose(q);q.update(revision=2,parent_digest=r['proposal_digest']);q['stages'][0]['required_guidance']=[]
        with self.assertRaises(ContractError):a.propose(q)

    def test_scope_and_guidance_survive_decision_cache_without_engagement(self):
        from arexon.cli.decisions import DecisionCache
        a,p,s,q=scoped();a.propose(q);c=DecisionCache();c.remember(a)
        b=SelectionSession(a._contracts,p,a._stages,agent_policy='SCOPE_BASED',decision_scope='test:scope:v1')
        self.assertEqual(c.reuse(b)['stage_selection'][0]['engagement_candidate_agent_ids'],[])
        self.assertEqual(b.prepare(s)[0].client_metadata()['selected_agents'],1)

    def test_scope_omit_cannot_remove_host_required_or_actor_dependency_skills(self):
        a,p,s,q=scoped();base=p['catalog']['skills'][0];agent=p['catalog']['agents'][0]
        child=copy.deepcopy(base);child.update(record_id='skl-'+'e'*32,name='dependency-child',dependencies=[base['record_id']])
        p['catalog']['skills'].append(child);agent['skill_ids']=[child['record_id']]
        b=SelectionSession(a._contracts,p,a._stages,agent_policy='SCOPE_BASED',required_skill_ids=[base['record_id']])
        q['snapshot_digest']=b.snapshot_digest;q['stages'][0]['skill_needs'][0].update(decision='OMIT',specialty='')
        r=b.propose(q)['stage_selection'][0]
        self.assertEqual(set(r['skill_ids']),{base['record_id'],child['record_id']})
        self.assertEqual(r['withheld_skill_ids'],[]);self.assertEqual(r['engagement_candidate_agent_ids'],[])
        self.assertEqual(b.prepare(s)[0].client_metadata()['selected_skills'],2)

    def test_used_skill_cannot_be_omitted_in_an_additive_round(self):
        a,p,s,q=scoped();r=a.propose(q);q.update(revision=2,parent_digest=r['proposal_digest'])
        q['stages'][0]['skill_needs'][0].update(decision='OMIT',specialty='')
        with self.assertRaises(ContractError):a.propose(q)

    def test_cached_scope_changes_do_not_replay_stale_decisions(self):
        from arexon.cli.decisions import DecisionCache
        a,p,s,q=scoped();a.propose(q);cache=DecisionCache();cache.remember(a)
        for kwargs in (dict(agent_policy='NEED_BASED',decision_scope='test:scope:v1'),dict(agent_policy='SCOPE_BASED',decision_scope='test:scope:v2')):
            b=SelectionSession(a._contracts,p,a._stages,**kwargs);self.assertIsNone(cache.reuse(b))

    def test_guidance_is_not_an_authority_or_tool_request(self):
        a,p,s,q=scoped();q['stages'][0]['required_guidance'][0]['execute']=True
        with self.assertRaises(ContractError):a.propose(q)

    def test_required_role_without_instruction_binding_is_incomplete(self):
        a,p,s,q=scoped();p['requirements']['agent_sources'][p['catalog']['agents'][0]['record_id']]=[]
        b=SelectionSession(a._contracts,p,a._stages,agent_policy='SCOPE_BASED');q['snapshot_digest']=b.snapshot_digest
        with self.assertRaises(ContractError) as error:b.propose(q)
        self.assertEqual(error.exception.code,'INCOMPLETE')


if __name__=='__main__':unittest.main()
