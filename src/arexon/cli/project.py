"""C08 BP04 project operations through a separately admitted operator boundary.

Ordinary installed CLI never grants project access from argv or imported JSON.
The reviewed external maintainer entry supplies ProjectHost after host admission.
"""
import re
from arexon.contracts import envelope,header
from arexon.contracts.validation import ContractError,canonical,identity,strict_json,validate_record
from arexon.policies import TrustedOperation
from arexon.state import ProjectStore,plan,append_intent

ACTOR='operator:local'
POLICY=identity({'policy':'BP04 exact local operator request; no external executable or native authority'})
CONFIG=identity({'configuration':'BP04 explicit project and owned namespace only'})


def result(operation,project,*,records=None,observation=None,message):
    value=envelope(operation,records=records)
    value.update(schema_version='3.0',project_id=project['project_id'],scope='BP04 admitted project metadata only; historical records do not supply current grants or verification',state_observation=observation)
    value['data_digest']=identity({k:value[k] for k in ('records','page','next_cursor','runtime_observation','state_observation')})
    validate_record(value)
    return value,message


class ProjectHost:
    """Only a reviewed host may instantiate this after admitting current resources.

    This is no OS sandbox or proof of local user authentication. The external host
    protects the interpreter, app, source root and private state ancestors against
    hostile concurrent native writes; all authority expires with the operation.
    """
    def __init__(self,root,target,build):self.root,self.target,self.build=root,target,build
    def run(self,arguments,stream):
        if self.build is None:raise ContractError('UNAVAILABLE')
        group,command,*args=arguments;options={}
        allowed={'--input','--expected-plan'}
        if (group,command) not in (('init','plan'),('init','apply'),('doctor','project'),('status','project'),('task','decision')):raise ContractError('UNSUPPORTED')
        if len(args)%2:raise ContractError()
        for flag,value in zip(args[::2],args[1::2]):
            if flag not in allowed or flag in options:raise ContractError()
            options[flag]=value
        if options.get('--input')!='-':raise ContractError('DENIED')
        data=strict_json(stream.read(1048577))
        # Project record is an inert identity request, never imported authority.
        if group=='task':
            if type(data) is not dict or set(data)!={'project','decision','edges','expected_generation','expected_revision','fence','operation_id','idempotency_key'}:raise ContractError()
            project=data['project']
            validate_record(data['decision'])
            if data['decision']['record_type']!='DecisionRecord':raise ContractError()
        else:project=data
        validate_record(project)
        if project['record_type']!='Project':raise ContractError()
        scope=plan(project,self.root,self.target,actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG,must_be_absent=group=='init',build=self.build)
        sd=identity(scope)
        if group=='init' and command=='plan':
            if '--expected-plan' in options:raise ContractError()
            request=header('Permission','per-')
            request.update(project_id=project['project_id'],record_class='REQUEST',actor={'actor_id':ACTOR,'role':'USER','assurance':'SELF_DECLARED','evidence_ids':[]},action='state.create',resource_id=project['project_id'],scope_digest=sd,instance_id=project['origin_instance_id'],decision='PENDING',expires_at=None,policy_digest=POLICY)
            return result('init.plan',project,records=[project,request],message='Read-only plan: '+sd+'. No state or grant created.')
        if group in ('init','task'):
            if '--expected-plan' not in options or re.fullmatch('sha256:[0-9a-f]{64}',options['--expected-plan']) is None:raise ContractError()
            if options['--expected-plan']!=sd:raise ContractError('DRIFT')
        elif '--expected-plan' in options:raise ContractError()
        actions=['state.read']+(['state.create'] if group=='init' else [])
        grants=[(action,project['project_id'],sd) for action in actions]
        write_key=None
        if group=='task':
            args={k:data[k] for k in ('edges','expected_generation','expected_revision','fence','operation_id','idempotency_key')}
            write_key=('state.write',data['operation_id'],append_intent(scope,data['decision'],actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG,**args))
            grants.append(write_key)
        # Fresh capability minted by the reviewed operator host, never by record
        # deserialization, persisted permission or a model instruction.
        with TrustedOperation(project=project,root=self.root,actor=ACTOR,grants=grants,host_ceiling=grants,policy_digest=POLICY,config_digest=CONFIG,deadline_ms=30000) as op:
            read=op.authorize('state.read',project['project_id'],sd)
            if group=='init':store=ProjectStore.create(op,self.target,scope,op.authorize('state.create',project['project_id'],sd),build=self.build)
            else:store=ProjectStore.open(op,self.target,scope,read,build=self.build)
            with store:
                records=[project]
                if group=='task':
                    from arexon.policies.rights import intake
                    decision=data['decision']
                    if decision.get('record_type')!='DecisionRecord':raise ContractError()
                    intake(store,op.authorize(*write_key),decision,**{k:data[k] for k in ('edges','expected_generation','expected_revision','fence','operation_id','idempotency_key')})
                    records.append(decision)
                observation=store.inspect(read)
                return result(group+'.'+command,project,records=records,observation=observation,message='Project metadata: generation '+str(observation['generation'])+', fence '+str(observation['fence'])+'. Qualification PARTIAL; stored evidence is historical.')
