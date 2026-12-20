"""C08 BP01 CLI. No project, SQLite, client, network or background process access."""
import sys
from arexon import __version__
from arexon.contracts import envelope, encode
from arexon.contracts.validation import ContractError

HELP = '''AreXoN AI Framework BP01
Usage: arexon [--format human|json|jsonl] [--profile PROFILE] COMMAND
       arexon --version
       arexon --help
Commands: doctor runtime, status runtime, update inspect
Admitted operator only: init plan/apply, doctor/status project, task decision
Explicit verification host: verify evaluate --task ID
Metadata: skills/agents list --input -; skills/agents show --id ID --input -
Explicit supplied-data WorkflowHost: task prepare/show/handoff, status task,
context recommend/plan/show, read page, skills validate, agents plan
(source adapter only; no installed admission).
Profiles: ECO, BALANCED, QUALITY, DEEP AUDIT (same mandatory BP01 checks)
Installed reader pages, skill activation, agent running, tokens and update-apply remain unsupported.
Use the installed absolute interpreter -I -S bootstrap vector; no global alias is installed.
'''
FUTURE = {'init','read','verify','checkpoint','resume','skills','agents','tokens','config','task','context'}


def parse(arguments):
    args = list(arguments)
    options = {'format': 'human', 'profile': 'BALANCED'}
    seen = set()
    while args and args[0].startswith('--') and args[0] not in ('--help','--version'):
        name = args.pop(0)[2:]
        if name not in options or name in seen or not args:
            raise ValueError('Invalid global option')
        value = args.pop(0)
        if (name == 'format' and value not in ('human','json','jsonl') or
            name == 'profile' and value not in ('ECO','BALANCED','QUALITY','DEEP AUDIT')):
            raise ValueError('Invalid global option value')
        options[name] = value
        seen.add(name)
    return options, args


def result_for(args, observation, project_host=None, *, workflow_host=None, workflow_stream=None,
               verification_host=None):
    if args == ['--help'] or not args:
        return envelope('cli.help'), HELP
    if args == ['--version']:
        return envelope('cli.version', runtime=observation), 'AreXoN AI Framework ' + __version__
    if args in (['doctor','runtime'],['status','runtime']):
        name = '.'.join(args)
        text = f"AreXoN {__version__} | {observation['os']} {observation['architecture']} | Python {observation['python_version']}\nRuntime inspection: PASS. Project/native/platform release qualification: NOT_RUN."
        return envelope(name, runtime=observation), text
    if args == ['update','inspect']:
        return envelope('update.inspect', runtime=observation), f'Installed version: {__version__}. Offline inspection only; automatic updates are unsupported.'
    if len(args)>=2 and (tuple(args[:2]) in (('init','plan'),('init','apply'),('doctor','project'),('status','project'),('task','decision'))):
        if project_host is None:raise ContractError('DENIED')
        return project_host.run(args,sys.stdin.buffer)
    if len(args)>=2 and tuple(args[:2]) in (('task','prepare'),('task','show'),('status','task'),('context','recommend'),('context','plan'),('context','show'),('task','handoff'),('read','page'),('skills','validate'),('agents','plan')):
        if workflow_host is None:
            return envelope('workflow.dispatch','UNSUPPORTED',message='Supplied workflow requires an explicitly provided host; installed admission is pending.'),None
        return workflow_host.run(args,sys.stdin.buffer if workflow_stream is None else workflow_stream)
    if len(args)>=2 and args[0] in ('skills','agents') and args[1] in ('list','show'):
        from arexon.cli.metadata import inspect
        return inspect(args,sys.stdin.buffer)
    if args[:1] == ['verify'] and verification_host is not None:
        return verification_host.run(args)
    if args and (args[0] in FUTURE or args[0] in ('doctor','status','update') and len(args) == 2 and args[1] in ('project','task','adapter','plan','apply')):
        return envelope('cli.dispatch', 'UNSUPPORTED', message='This operation belongs to a later package.', remedy='Use --help for BP01 commands.'), None
    return envelope('cli.parse', 'INVALID_INPUT', message='Invalid command or arguments.', remedy='Use --help; global options precede the command.'), None


def main(arguments=None, *, project_host=None, workflow_host=None, verification_host=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    fallback_format = 'json' if any(a in ('json','jsonl') for a in arguments) else 'human'
    may_write = project_host is not None
    try:
        options, args = parse(arguments)
        may_write = may_write or (verification_host is not None and args[:2] in
                                  (['verify','record'], ['verify','complete']))
        fallback_format = options['format']
        from arexon.installation import observe_runtime
        observation = observe_runtime()
        value, human = result_for(args, observation, project_host, workflow_host=workflow_host,
                                  verification_host=verification_host)
    except ContractError as error:
        value,human=envelope('cli.operation',error.code,message='Operation rejected in the stated scope.',remedy='Use the reviewed operator entry for project state; strict input, current scope and backend are required.'),None
    except OSError:
        value,human=envelope('cli.operation','UNAVAILABLE',message='Owned resource unavailable; no implicit initialization or repair.'),None
    except ValueError:
        value, human = envelope('cli.parse', 'INVALID_INPUT', message='Invalid command or arguments.', remedy='Use --help; do not repeat incompatible flags.'), None
    except KeyboardInterrupt:
        value, human = envelope('cli.run', 'CANCELLED', message='Operation cancelled; inspect project effects before any retry.' if may_write else 'Operation cancelled; no project state was changed.'), None
    except Exception:
        value, human = envelope('cli.run', 'FAILED', message='Runtime inspection failed; details were withheld.'), None
    if may_write and value['outcome']!='OK':value['scope']='Trusted operator request; inspect effects before retrying'
    try:
        if fallback_format in ('json','jsonl'):
            sys.stdout.buffer.write(encode(value))
            sys.stdout.buffer.flush()
        else:
            sys.stdout.write((human or value['diagnostics'][0]['message']) + '\n')
            sys.stdout.flush()
    except (BrokenPipeError, OSError):
        # Avoid a second flush failure during interpreter shutdown.
        import os
        try:
            with open(os.devnull, 'wb') as sink:
                os.dup2(sink.fileno(), sys.stdout.fileno())
        except OSError:
            pass
        return 7
    return value['exit_code']
