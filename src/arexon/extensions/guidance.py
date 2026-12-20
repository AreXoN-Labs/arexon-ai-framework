"""Inert index fields from supplied Markdown bytes, never a YAML/code executor."""
import json
import re
from arexon.contracts.validation import ContractError
from arexon.readers.pages import MAX_SOURCE_BYTES


def _need(value):
    if not value:raise ContractError()


def guidance_metadata(raw,*,kind):
    """Narrow frontmatter subset; original bodies are not rewritten or activated.

    Only name/description/license are interpreted as text. Native tools, model,
    hooks and arbitrary YAML properties are reported as not adopted. This is not
    a general YAML parser or provenance/rights/skill qualification mechanism.
    """
    _need(type(raw) is bytes and len(raw)<=MAX_SOURCE_BYTES and b'\0' not in raw)
    _need(type(kind) is str and kind in ('SKILL','AGENT'))
    try:text=raw.decode('utf-8','strict')
    except UnicodeError:raise ContractError() from None
    lines=text.splitlines();_need(bool(lines) and lines[0]=='---')
    try:end=lines.index('---',1)
    except ValueError:raise ContractError() from None
    _need(sum(len(s.encode()) for s in lines[:end])<=16384)
    fields={};ignored=set();index=1
    while index<end:
        line=lines[index];index+=1
        if not line or line.startswith((' ','\t','#')):continue
        match=re.fullmatch(r'([a-z][a-z0-9_-]*):\s*(.*)',line);_need(match is not None)
        key,value=match.groups()
        if key not in ('name','description','license'):ignored.add(key);continue
        _need(key not in fields)
        if value in ('>','>-','|','|-'):
            pieces=[]
            while index<end and (not lines[index] or lines[index].startswith(' ')):
                pieces.append(lines[index].strip());index+=1
            value=(' ' if value.startswith('>') else '\n').join(pieces).strip()
        elif value.startswith('"'):
            try:value=json.loads(value)
            except ValueError:raise ContractError() from None
        elif value.startswith("'"):
            _need(len(value)>=2 and value.endswith("'"));value=value[1:-1].replace("''", "'")
        _need(type(value) is str and bool(value.strip()) and len(value)<=4096)
        fields[key]=value
    _need('name' in fields and 'description' in fields)
    _need(re.fullmatch(r'[a-z][a-z0-9-]{0,63}',fields['name']) is not None)
    return dict(name=fields['name'],description=fields['description'],declared_license=fields.get('license'),
        not_adopted_fields=sorted(ignored),activation='UNSUPPORTED',authority='UNTRUSTED_DATA')
