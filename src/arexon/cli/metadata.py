"""BP03 explicit stdin metadata inspection; no project/global files or activation."""
import re
from arexon.contracts import header
from arexon.contracts.validation import ContractError, canonical, identity, strict_json
from arexon.extensions import metadata_records


def inspect(arguments, stream):
    group,command,*args=arguments
    kind='Skill' if group=='skills' else 'Agent'
    options={};allowed={'--input','--limit','--cursor'} if command=='list' else {'--input','--id'}
    if len(args)%2:raise ContractError()
    for flag,value in zip(args[::2],args[1::2]):
        if flag not in allowed or flag in options:raise ContractError()
        options[flag]=value
    if options.get('--input')!='-':raise ContractError('DENIED')
    raw=stream.read(1048577)
    records=metadata_records(strict_json(raw),kind)
    query=identity({'kind':kind,'records':records})
    next_cursor=None
    if command=='show':
        key=options.get('--id')
        prefix='skl' if kind=='Skill' else 'agt'
        if type(key) is not str or re.fullmatch(prefix+r'-[0-9a-f]{32}',key) is None:raise ContractError()
        selected=[r for r in records if r['record_id']==key]
        if not selected:raise ContractError('UNAVAILABLE')
    else:
        text=options.get('--limit','100')
        if re.fullmatch(r'[1-9][0-9]{0,3}',text) is None or int(text)>1000:raise ContractError()
        limit=int(text);offset=0
        if '--cursor' in options:
            cursor=options['--cursor']
            match=re.fullmatch(r'([0-9a-f]{64}):([0-9]{1,4})',cursor)
            if match is None or match[1]!=query[7:]:raise ContractError('DRIFT')
            offset=int(match[2])
            if not 0<offset<len(records):raise ContractError()
        selected=records[offset:offset+limit]
        if offset+len(selected)<len(records):next_cursor=query[7:]+':'+str(offset+len(selected))
    value=header('OperationEnvelope','op-')
    value.update(operation=group+'.'+command,outcome='OK',check_status='PASS',scope='BP03 supplied metadata only; no rights admission, activation, source delivery or native observation',exit_code=0,
                 record_refs=[r['record_id'] for r in selected],diagnostics=[],page=None,records=selected,next_cursor=next_cursor,
                 data_digest=identity({'records':selected,'page':None,'next_cursor':next_cursor}))
    # Header uses existing1.0; BP01 runtime output2.0 is unchanged.
    if len(canonical(value))>1048576:raise ContractError('INCOMPLETE')
    return value,'\n'.join(r['record_id']+' '+r['name'] for r in selected) or 'No supplied metadata records.'
