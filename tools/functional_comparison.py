#!/usr/bin/env python3
"""Render evidence-bounded functional coverage; unknown never becomes a point zero.

Ordinal completeness scores and equal leaf weights are declared judgments. These
figures are neither benchmarks nor percentages of code, speed, quality or tokens.
"""
import argparse
import csv
import html
import hashlib
import io
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARMS={'A':('native',),'B':('native','ecc_added'),'C':('native','arexon_added'),'Future C':('native','arexon_added','target_arexon')}

def _need(condition):
    if not condition:raise ValueError('Invalid functional comparison data')

def validate(data):
    _need(type(data) is dict and type(data.get('rows')) is list and 87<=len(data['rows'])<=1000)
    seen=set();ucfs=[]
    for row in data['rows']:
        _need(type(row) is dict and type(row.get('id')) is str and row['id'] not in seen)
        seen.add(row['id']);_need(type(row.get('ucf_ids')) is list);ucfs+=row['ucf_ids']
        if row['ucf_ids']:_need(row['ucf_ids']==[row['id']])
        _need(all(type(row.get(k)) is str and row[k] for k in ('name','category','common_scope')))
        if row.get('assessment_axis')=='GUIDANCE_ARTIFACT_SCOPE_ONLY':
            _need(row.get('content_outcomes')=='UNKNOWN')
            _need(type(row.get('native_content_ids')) is list and all(type(v) is str for v in row['native_content_ids']))
            if row['arexon_added']['score'] is not None:_need(bool(row['native_content_ids']))
        for field in ('native','ecc_added','arexon_added','target_arexon'):
            item=row.get(field);_need(type(item) is dict);score=item.get('score')
            _need(score is None or (type(score) is int and score in (0,25,50,75,100)))
            _need(bool(item.get('basis') or item.get('assumptions')))
            sources=item.get('evidence');_need(type(sources) is list and (bool(sources) or score is None))
            bounds=item.get('bounds',{'lower':score or 0,'upper':100 if score is None else score})
            _need(type(bounds) is dict and all(type(bounds.get(k)) is int for k in ('lower','upper')))
            _need(0<=bounds['lower']<=bounds['upper']<=100)
            if score is not None:_need(bounds['lower']<=score<=bounds['upper'])
            if score==0:_need(bounds['lower']==bounds['upper']==0)
            for source in sources:
                _need(type(source) is str and not any(s in source for s in ('/Users/','javascript:','data:','file:')))
                if source.startswith('https://'):
                    from urllib.parse import urlsplit
                    url=urlsplit(source);_need(bool(url.netloc) and url.username is None and url.password is None)
                else:
                    path=source.split('#',1)[0];_need(not Path(path).is_absolute() and not path.startswith('.'))
                    resolved=(ROOT/path).resolve();_need(resolved.is_relative_to(ROOT) and resolved.is_file())
    if 'alpha_assessment' in data:
        for row in data['rows']:
            _need(row.get('alpha_scope') in ('SM01_CORE','OPTIONAL_LOCAL','PUBLIC_MACOS_PREREQUISITE',
                                             'DEFERRED','COMPARISON_ONLY'))
            _need(row.get('alpha_scope') != 'COMPARISON_ONLY' or not row['ucf_ids'])
    expected={'UCF-'+str(n).zfill(3) for n in range(1,87)}|{'UCF-088'}
    _need(len(ucfs)==87 and set(ucfs)==expected)
    snapshot=data.get('canonical_snapshot')
    if snapshot is not None:
        _need(type(snapshot) is dict and type(snapshot.get('source_revision')) is str)
        _need(re.fullmatch(r'[0-9a-f]{40}',snapshot['source_revision']) is not None)
        _need(snapshot.get('path')=='docs/reports/capability-progress.csv')
        _need(snapshot.get('locator')=='https://github.com/AreXoN-Labs/arexon-ai-framework/blob/'
              +snapshot['source_revision']+'/'+snapshot['path'])
        for row in data['rows']:
            if not row['ucf_ids']:continue
            item=row['arexon_added']
            _need(item.get('canonical_snapshot_revision')==snapshot['source_revision'])
            _need(item.get('canonical_progress_status') in ('NOT_STARTED','IN_PROGRESS','PARTIAL','IMPLEMENTED','VERIFIED','BLOCKED'))
            _need(item.get('canonical_qualification',{}).get('source_revision')==snapshot['source_revision'])
            for pin in item.get('source_pins',[]):
                _need(pin.get('observation_scope')=='HISTORICAL_INTENSIVE03_IMMUTABLE_GIT_BYTES_NOT_CURRENT_840_SOURCE')
                _need(type(pin.get('source_revision')) is str and '/blob/'+pin['source_revision']+'/' in pin.get('locator',''))
    association=data.get('ecosystem_association_scope')
    if association is not None:
        _need(type(association) is dict and association.get('matrix')=='docs/reports/native-ecosystem-coverage.csv')
        matrix_hash=hashlib.sha256((ROOT/association['matrix']).read_bytes()).hexdigest()
        _need(data.get('source_matrix_sha256')==association.get('input_sha256')==matrix_hash)
    delivery=data.get('current_native_delivery')
    if delivery is not None:
        _need(type(delivery) is dict and delivery.get('effectiveness')=='UNKNOWN_ALL_CONTENT_OUTCOMES')
        inventory=delivery.get('inventory');_need(type(inventory) is dict)
        _need(set(inventory)=={'SKILL','AGENT','COMMAND','PROCEDURE','RULE','TEMPLATE','WORKFLOW'})
        _need(all(type(n) is int and n>=0 for n in inventory.values()))
        _need(sum(inventory.values())==delivery.get('entries'))
        _need(type(delivery.get('wheel_sha256')) is str and re.fullmatch(r'[0-9a-f]{64}',delivery['wheel_sha256']) is not None)
        _need(delivery.get('count_interpretation')=='SOURCE_ARTIFACT_COUNTS_NOT_UNIQUE_FUNCTIONS_OR_QUALITY_PERCENTAGES')
        future=data.get('planned_native_expansion');_need(type(future) is dict)
        planned=future.get('status')=='PLANNED_NOT_QUALIFIED' and future.get('rule_engine')=='PLANNED_NOT_RUN'
        observed=future.get('status')=='BOUNDED_DELIVERY_OBSERVED_OUTCOMES_UNKNOWN' and future.get('rule_engine')=='BOUNDED_RULE_PREPARATION_INSTALLED_OUTCOMES_UNKNOWN'
        _need(planned or observed)
        if observed:
            subset=data.get('native_rule_manager_subset',{})
            _need(subset.get('status')=='PARTIAL_BOUNDED_INSTALLED_FLOW' and subset.get('score_effect')=='NONE')
            _need(subset.get('evidence_report')=='docs/reports/intelligent-rules.json')
            _need(type(subset.get('wheel_sha256')) is str and
                  re.fullmatch(r'[0-9a-f]{64}',subset['wheel_sha256']) is not None)
            _need(delivery.get('entries')==future.get('entries') and delivery['inventory']==future['inventory'])
        _need(type(future.get('inventory')) is dict and set(future['inventory'])==set(inventory))
        _need(all(type(n) is int and n>=0 for n in future['inventory'].values()))
        _need(sum(future['inventory'].values())==future.get('entries'))
        source=data.get('current_native_source_inventory')
        if source is not None:
            _need(type(source) is dict and type(source.get('inventory')) is dict and set(source['inventory'])==set(inventory))
            _need(all(type(n) is int and n>=0 for n in source['inventory'].values()) and sum(source['inventory'].values())==source.get('entries'))
            _need(source.get('status') in ('SOURCE_DATA_ASSEMBLED_CURRENT_C09_NOT_RECORDED','SOURCE_DATA_ASSEMBLED_WITH_SEPARATE_INSTALLED_EVIDENCE'))
            _need(source.get('effectiveness')=='UNKNOWN_ALL_CONTENT_OUTCOMES')
    return data


def combined(row,arm):
    entries=[row[k] for k in ARMS[arm]];known=[e['score'] for e in entries if e['score'] is not None]
    score=max(known) if known else None
    if score==0 and any(e['score'] is None for e in entries):score=None
    lower=max(e.get('bounds',{}).get('lower',e['score'] or 0) for e in entries)
    upper=max(e.get('bounds',{}).get('upper',100 if e['score'] is None else e['score']) for e in entries)
    return dict(score=score,lower=lower,upper=upper,partial_evidence=upper>lower)

def summarize(rows,arm):
    values=[combined(r,arm) for r in rows];known=[v['score'] for v in values if v['score'] is not None];n=len(values)
    return dict(features=n,known=len(known),unknown=n-len(known),known_mean=round(sum(known)/len(known),2) if known else None,
                lower=round(sum(v['lower'] for v in values)/n,2) if n else None,upper=round(sum(v['upper'] for v in values)/n,2) if n else None,
                complete=sum(v['score']==100 for v in values))

def compute(data):
    rows=data['rows'];categories=sorted({r['category'] for r in rows})
    result=dict(whole={a:summarize(rows,a) for a in ARMS},core87={a:summarize([r for r in rows if r['ucf_ids']],a) for a in ARMS},extras={a:summarize([r for r in rows if not r['ucf_ids']],a) for a in ARMS},categories={c:{a:summarize([r for r in rows if r['category']==c],a) for a in ARMS} for c in categories})
    if 'current_native_delivery' in data:
        result['current_native_delivery']=data['current_native_delivery']
        result['planned_native_expansion']=data['planned_native_expansion']
        result['ecosystem_association_scope']=data['ecosystem_association_scope']
        result['methodology_version']=data['methodology_version']
        result['canonical_snapshot']=data.get('canonical_snapshot')
        result['current_native_source_inventory']=data.get('current_native_source_inventory')
        result['historical_native_delivery']=data.get('historical_native_delivery',[])
        result['native_rule_manager_subset']=data.get('native_rule_manager_subset')
    return result

def proven_exclusives(rows):
    """Unknowns and implicit zero ratings never establish positive absence."""
    result={}
    for field in ('native','ecc_added','arexon_added'):
        others=[f for f in ('native','ecc_added','arexon_added') if f!=field]
        result[field]=[r['name'] for r in rows if (r[field]['score'] or 0)>0
            and all(r[f]['score']==0 and r[f].get('absence_established') is True
                    and r[f].get('evidence') for f in others)]
    return result

def inventory_text(data):
    """Inventory is an independent axis and never feeds ordinal arithmetic."""
    d=data.get('current_native_delivery')
    if not d:return ''
    future=data['planned_native_expansion'];scope=data['ecosystem_association_scope']
    counts=', '.join(str(n)+' '+kind.lower() for kind,n in d['inventory'].items())
    source=data.get('current_native_source_inventory',{})
    source_note=(f"Current source inventory: {source['entries']} artifacts, {source['status']}. "
        "This source observation is separate from the installed reference. ") if source.get('entries')!=d['entries'] and source else ''
    return (source_note+f"Recorded native delivery: {d['entries']} source artifacts ({counts}). "
        f"Exact wheel sha256:{d['wheel_sha256']}. Qualification covers integrity and installed flows only; "
        "effectiveness of all content remains UNKNOWN. "
        +d['observed_checks']+' '

        +f"Intelligent rule preparation: {future['rule_engine']}. Neither artifact counts nor this observation change the ordinal scores. "
        +f"The reused ECC matrix retains {scope['ecc_ledger_records']} source records and {scope['canonical_skills']} canonical skills; "
        +f"{scope['source_map_paths']} skill-source paths and {d['entries']} native artifacts are different denominators. "
        "Associations are not functional parity, unique-feature counts, or a quality percentage.")

def rule_mechanism_text(data):
    if not data.get('native_rule_manager_subset'):return ''
    return ('One additional bounded mechanism is observed: task-scoped inert rule preparation. '
        'It preserves mandatory project guidance, declared dependencies/conflicts and exact-content aliases; '
        'rechecks selected bytes on process-RAM cache hits; and preflights imports before effects. '
        'Prepared context keeps all applicable mandatory guidance and dependencies; recommendations require '
        'an explicit choice by the current host model. The read-only candidate plan is advisory. '
        'Five installed checks passed on the exact intelligent-rules wheel. Lexical applicability is not '
        'semantic AI understanding, declared-edge conflict checks are not general prose contradiction detection, '
        'and prepared frames are not native client receipt or instruction-use compliance. '
        'This is one scoped observation linked to existing UCF areas; no new UCF, ordinal point, or all-resource '
        'quality claim is added. Process timing and RSS samples are observations of the read-only '
        'recommendation preview with tracing enabled. The final single prepared-context pilot is '
        'reported separately; neither observation is a matched speed, token-saving or quality comparison.')

def esc(value):return html.escape(str(value),quote=True)

def label(value):return 'UNKNOWN' if value is None else str(value)+'%'

def evidence(item):
    links=[]
    for source in item['evidence']:
        href=source if source.startswith('https://') else '../../'+source
        links.append('<a href="'+esc(href)+'">'+esc(source)+'</a>')
    canonical=''
    if item.get('canonical_snapshot_revision'):
        canonical=('<p class="muted">Canonical register at '+esc(item['canonical_snapshot_revision'])+': '
            +esc(item['canonical_progress_status'])+'; original qualification '
            +esc(item['canonical_qualification']['status'])+'. This is separate from the bounded comparison score.</p>')
    return '<p>'+esc(item.get('basis','; '.join(item.get('assumptions',[]))))+'</p><p class="muted">'+esc(item.get('qualification',''))+'</p>'+canonical+'<ul>'+''.join('<li>'+a+'</li>' for a in links)+'</ul>'

def historical_comparison_observed(data):
    return data.get('verification', {}).get('matched_27_trials') == 'HISTORICAL_OBSERVED'


def render(data,stats):
    rows=data['rows'];category_charts=[];category_rows=[]
    for category,arms in stats['categories'].items():
        bars=[]
        for arm,value in arms.items():
            cls={'A':'a','B':'b','C':'c','Future C':'future'}[arm]
            bars.append(f'<div class="barrow"><span>{esc(arm)}</span><div class="bar {cls}" aria-hidden="true"><i style="width:{value["lower"]}%"></i><b style="left:{value["lower"]}%;width:{value["upper"]-value["lower"]}%"></b></div><strong>{value["lower"]:.1f}–{value["upper"]:.1f}%</strong></div>')
        category_charts.append('<section class="chart"><h3>'+esc(category)+'</h3><p class="muted">'+str(next(iter(arms.values()))['features'])+' equally weighted features</p>'+''.join(bars)+'</section>')
        category_rows.append('<tr><th scope="row">'+esc(category)+'</th>'+''.join('<td>'+('UNKNOWN' if v['known_mean'] is None else f'{v["known_mean"]:.1f}%')+f'<small>{v["known"]}/{v["features"]} scored; bounds {v["lower"]:.1f}–{v["upper"]:.1f}%</small></td>' for v in arms.values())+'</tr>')
    cells=[]
    for row in rows:
        scores=[]
        for arm in ARMS:
            v=combined(row,arm);text=label(v['score']);prefix=''
            text=text+('*' if v['score'] is not None and v['partial_evidence'] else '')
            scores.append('<td class="number">'+prefix+text+'</td>')
        details='<details><summary>Scope, evidence and limits</summary><p>'+esc(row['common_scope'])+'</p>'
        if row.get('assessment_axis')=='GUIDANCE_ARTIFACT_SCOPE_ONLY':
            details+='<p><strong>Guidance availability axis; specialist outcomes UNKNOWN.</strong> Representative native entries: '+esc(', '.join(row.get('native_content_ids',[])) or 'No sufficient specialized-scope evidence assigned.')+'</p>'
        for key,title in [('native','Native Codex'),('ecc_added','ECC addition'),('arexon_added','AreXoN addition'),('target_arexon','Planned AreXoN')]:details+='<h4>'+title+' · '+label(row[key]['score'])+'</h4>'+evidence(row[key])
        details+='<p>'+esc(row.get('notes',''))+'</p></details>'
        search=esc((row['id']+' '+row['name']+' '+row['category']+' '+row['common_scope']).lower())
        cells.append('<tr id="feature-'+esc(row['id'])+'" data-category="'+esc(row['category'])+'" data-search="'+search+'"><th scope="row"><span class="tag">'+esc(row['id'])+'</span> '+esc(row['name'])+'<small>'+esc(row['category'])+'</small>'+details+'</th>'+''.join(scores[:3])+'<td class="number">'+label(row['ecc_added']['score'])+'</td><td class="number">'+label(row['arexon_added']['score'])+'</td>'+scores[3]+'</tr>')
    overview=[]
    for arm,value in stats['whole'].items():overview.append('<tr><th scope="row">'+esc(arm)+'</th>'+f'<td>{value["lower"]:.1f}–{value["upper"]:.1f}%</td><td>'+('UNKNOWN' if value['known_mean'] is None else f'{value["known_mean"]:.1f}%')+f'</td><td>{value["known"]}/{value["features"]}</td><td>{value["unknown"]}</td><td>{value["complete"]}</td></tr>')
    missing=[r for r in rows if r['arexon_added']['score']==0];partial=[r for r in rows if r['arexon_added']['score'] in (25,50,75)]
    exclusives=proven_exclusives(rows)
    unique='<ul>'+''.join('<li><strong>'+esc(k)+'</strong>: '+(esc('; '.join(v)) if v else 'No exclusive function established by positive absence evidence in both other components.')+'</li>' for k,v in exclusives.items())+'</ul>'
    crosswalk=data.get('native_feature_crosswalk',[])
    cross='<pre>'+esc(json.dumps(crosswalk,indent=2,ensure_ascii=False))+'</pre>' if crosswalk else '<p>Native features are mapped to the common rows; no extra duplicate weight.</p>'
    document = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AreXoN · Codex / ECC / AreXoN functional comparison</title><style>
:root{color-scheme:dark;--bg:#06111b;--panel:#0d1d2b;--text:#e5eff7;--muted:#a9bacb;--line:#314859;--a:#b9c6d2;--b:#76aefe;--c:#29d6e5;--future:#f3cb7c}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 system-ui,-apple-system,sans-serif}main,header,nav,footer{max-width:1440px;margin:auto;padding:24px}header{border-bottom:1px solid var(--line)}.brand{letter-spacing:.13em;color:var(--c);font-size:13px;font-weight:700}h1{font-size:clamp(26px,4vw,40px);line-height:1.2;max-width:1000px}h2{font-size:25px;margin-top:48px}h3{font-size:18px;margin:0}h4{font-size:15px;margin-bottom:8px}p{max-width:1050px}a{color:var(--c);text-underline-offset:3px}nav{display:flex;flex-wrap:wrap;gap:24px;padding-top:16px;padding-bottom:16px}nav a{min-height:44px;display:inline-flex;align-items:center}small,.muted{color:var(--muted)}small{display:block;font-size:12px}.note{border-left:3px solid var(--c);padding:12px 20px;background:var(--panel)}.table-scroll{overflow:auto;border:1px solid var(--line);border-radius:8px;margin:16px 0}table{border-collapse:collapse;width:100%;font-size:14px}caption{text-align:left;padding:16px;color:var(--muted)}th,td{border-bottom:1px solid var(--line);padding:14px 16px;vertical-align:top;text-align:left}thead th{background:#152a3a;position:sticky;top:0;z-index:1}tbody th{font-weight:500;min-width:330px}td{font-variant-numeric:tabular-nums}tr:target{outline:2px solid var(--c)}.matrix{min-width:1220px}.number{white-space:nowrap;min-width:115px}details{font-size:13px;max-width:700px;margin-top:12px}summary{cursor:pointer;min-height:44px;display:flex;align-items:center;color:var(--c)}details li{overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px;max-height:420px;overflow:auto;background:var(--panel);padding:16px}.tag{font-size:11px;color:var(--c);white-space:nowrap}.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:16px}.chart{background:var(--panel);border:1px solid var(--line);padding:20px;border-radius:8px}.barrow{display:grid;grid-template-columns:62px minmax(80px,1fr) 116px;gap:8px;align-items:center;margin-top:10px;font-size:12px}.bar{height:13px;background:#1a3041;position:relative;border-radius:2px;overflow:hidden}.bar i,.bar b{position:absolute;height:100%;top:0}.bar i{left:0;background:var(--a)}.bar.b i{background:var(--b)}.bar.c i{background:var(--c)}.bar.future i{background:var(--future)}.bar b{background:repeating-linear-gradient(45deg,#7c93a644 0,#7c93a644 3px,transparent 3px,transparent 6px)}.bar.future{border:1px dashed var(--future)}.filters{display:flex;gap:16px;align-items:end;flex-wrap:wrap}label{display:grid;gap:6px;font-size:13px}input,select,button{font:inherit;background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:6px;padding:10px;min-height:44px}input{min-width:250px}button{cursor:pointer}a:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,button:focus-visible,.table-scroll:focus-visible{outline:3px solid var(--c);outline-offset:3px}.skip{position:absolute;top:-80px}.skip:focus{top:0;background:var(--panel);z-index:5;padding:16px}footer{border-top:1px solid var(--line);color:var(--muted)}[hidden]{display:none!important}@media(max-width:600px){main,header,nav,footer{padding:16px}.barrow{grid-template-columns:60px minmax(60px,1fr) 104px}.filters,label,input,select{width:100%}th,td{padding:12px}}@media print{body{background:white;color:black}nav,.filters{display:none}.table-scroll{overflow:visible}table{font-size:9px}.matrix{min-width:0}thead th{position:static;background:#eee}details> :not(summary){display:block}details{max-width:none}.muted,small{color:#444}a{color:#164d64}.charts{display:block}.chart{break-inside:avoid;background:white;color:black}h2{break-before:auto}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
</style></head><body><a class="skip" href="#overview">Skip to results</a><header><div class="brand">AREXON LABS · EVIDENCE REVIEW</div><h1>Codex, ECC and AreXoN<br>Functional coverage</h1><p>Current implementation and conditional target · '''+esc(data.get('evidence_snapshot_date',''))+''' · '''+str(len(rows))+''' common feature areas</p><p class="note">A = native Codex. B = the same Codex + ECC. C = the same Codex + AreXoN. Native functions are inherited once. This is <strong>not</strong> a benchmark of code quality, speed or token savings.</p></header><nav aria-label="Report sections"><a href="#overview">Overall</a><a href="#categories">Categories</a><a href="#matrix">Full matrix</a><a href="#gaps">Gaps & distinctive scope</a><a href="#method">Method & sources</a></nav><main>
<section id="overview"><h2>Overall coverage — uncertainty stays visible</h2><p>The interval bounds all equally weighted rows. Unknown contributes no point score: 0 and 100 are mathematical interval endpoints only. The mean is conditional on scored rows, with different denominators; it must not be used as a standalone ranking. Partial evidence also leaves unconfirmed scope.</p><div class="table-scroll" tabindex="0" aria-label="Overall functional scores"><table><caption>Shared '''+str(len(rows))+'''-feature denominator · scores are ordinal judgments, not a measured engineering completion ratio</caption><thead><tr><th scope="col">Configuration</th><th scope="col">Coverage bounds</th><th scope="col">Scored-only mean</th><th scope="col">Scored / all</th><th scope="col">UNKNOWN</th><th scope="col">100% scope</th></tr></thead><tbody>'''+''.join(overview)+'''</tbody></table></div><p>Future C assumes all 87 planned capabilities meet their original scope, with Codex and ECC held at today's snapshot. It is a conditional projection, not implemented functionality or a promised release.</p></section>
<section id="categories"><h2>Category coverage</h2><p>Solid = evidenced lower bound. Hatched = unconfirmed potential. Dashed gold = future projection. Every bar has a textual percentage range; color is not the only signal.</p><div class="charts">'''+''.join(category_charts)+'''</div><div class="table-scroll" tabindex="0" aria-label="Category percentage table"><table><caption>Scored-only category means with evidence counts and complete-denominator bounds</caption><thead><tr><th scope="col">Category</th>'''+''.join('<th scope="col">'+esc(a)+'</th>' for a in ARMS)+'''</tr></thead><tbody>'''+''.join(category_rows)+'''</tbody></table></div></section>
<section id="matrix"><h2>Complete functional matrix</h2><p>0% absent · 25% basic implementation · 50% partial implementation · 75% working with limitations · 100% complete in the stated common scope. UNKNOWN means insufficient evidence. * marks an assigned level whose remaining support is not fully established; the separate bounds retain that uncertainty.</p><div class="filters"><label for="search">Find a feature<input id="search" type="search" placeholder="Name, capability ID or scope"></label><label for="category">Category<select id="category"><option value="">All categories</option>'''+''.join('<option>'+esc(c)+'</option>' for c in stats['categories'])+'''</select></label><button id="clear" type="button">Clear filters</button></div><p id="visible" role="status" aria-live="polite">All '''+str(len(rows))+''' rows visible</p><div class="table-scroll" tabindex="0" aria-label="Scrollable complete functional matrix"><table class="matrix"><caption>Native base and incremental implementation are shown separately; B/C never add percentages of the same function.</caption><thead><tr><th scope="col">Function / shared scope</th><th scope="col">A · Codex</th><th scope="col">B · + ECC</th><th scope="col">C · + AreXoN</th><th scope="col">ECC added</th><th scope="col">AreXoN added</th><th scope="col">Future C</th></tr></thead><tbody id="matrix-body">'''+''.join(cells)+'''</tbody></table></div><noscript><p>All rows and evidence remain available without JavaScript; filtering requires JavaScript.</p></noscript></section>
<section id="gaps"><h2>Distinctive mechanisms and remaining gaps</h2><p>Native Codex is the execution, model and client foundation of both B and C; native features cannot be exclusive to A in this comparison. ECC adds a broad existing instruction/recipe library and selected implementations. AreXoN adds explicit typed metadata, source/instruction integrity, scoped context composition and measured local coordination. Presence of guidance is distinct from deterministic runtime enforcement. These are scope distinctions, not evidence of superior results.</p>'''+unique+'''<h3>AreXoN additions not yet implemented</h3><p>These are additions, not missing native Codex functionality in configuration C. An inherited native implementation may already cover some of the common scope.</p><ul>'''+''.join('<li>'+esc(r['id']+' — '+r['name'])+'</li>' for r in missing)+'''</ul><h3>Partial AreXoN additions</h3><p>'''+esc(', '.join(r['id'] for r in partial))+'''</p><h3>Strengths and limitations</h3><ul><li>Codex: current documented native CLI/App Server, agents, skills and client capabilities; surface/account/version constraints and local conformance remain separate.</li><li>ECC: concrete specialist guidance breadth and selected source implementations; an instruction or audit association does not establish native enforcement or matched task quality.</li><li>AreXoN: working bounded local integrity/context/state/coordination APIs; many planned functions and platform/distribution scopes remain incomplete. No broad uniqueness or ECC parity is proven by this matrix.</li></ul></section>
<section id="method"><h2>Method, provenance and limits</h2><p>One row describes one declared common scope. A is native Codex. B/C use the maximum evidenced level of the native base and the addition, never their sum. Complementary partial implementations are not assumed to produce complete coverage. Category and total scores weight rows equally; changing feature granularity or priority weights changes the result. Specialist content breadth is not equivalent to a new runtime engine.</p><p>Evidence strength is recorded independently from completeness. Current official documentation does not prove local version/account conformance; source-only code is distinct from the installed candidate. The ECC audit is reused, not repeated. The 87 AreXoN capability IDs and all 11 open limitations remain unchanged. <!-- benchmark-evidence --></p><p><a href="functional-comparison.json">Full machine-readable matrix</a> · <a href="functional-comparison.csv">Flat CSV</a> · <a href="functional-comparison-summary.json">Calculated summaries</a></p><details><summary>Native feature crosswalk — mapped without extra weight</summary>'''+cross+'''</details><p>Finite source coverage: all mapped original UCF areas, the accepted ECC inventory and material currently documented native surfaces are included. This is not a guarantee of every future plugin, account-specific rollout or undocumented product feature.</p></section></main><footer>Original local report · no external assets, analytics, fonts or runtime dependencies · no publication performed.</footer><script>
(()=>{'use strict';const rows=[...document.querySelectorAll('#matrix-body tr')],q=document.getElementById('search'),c=document.getElementById('category'),status=document.getElementById('visible');function filter(){let n=0;const term=q.value.toLocaleLowerCase();for(const r of rows){const yes=(!c.value||r.dataset.category===c.value)&&r.dataset.search.includes(term);r.hidden=!yes;if(yes)n++;}status.textContent=n+' of '+rows.length+' rows visible'+(n===0?' — no matching feature':'');}q.addEventListener('input',filter);c.addEventListener('change',filter);document.getElementById('clear').addEventListener('click',()=>{q.value='';c.value='';filter();q.focus();});})();
</script></body></html>'''
    if historical_comparison_observed(data):
        benchmark = ('The accepted historical comparison observed 27 trial slots. '
                     '<a href="observed-client-comparison.md">See the matched trials and exclusions.</a> '
                     'This matrix measures functional scope.')
    else:
        benchmark = 'A matched task comparison is outside the evidence recorded for this matrix.'
    document = document.replace('<!-- benchmark-evidence -->', benchmark)
    provenance = ('<aside class="note"><strong>Compared source snapshots.</strong> '
        'ECC v2.2.3 · <code>'+esc(data['ecc_source_snapshot'])+'</code>. '
        'Native Codex scores describe current official documentation captured on 14 December 2026; '
        'they do not certify every feature in local CLI v0.177.4. '
        'Local version/account/surface conformance remains separately qualified.</aside>')
    coverage = data['coverage']
    implementation_note = ('<p><strong>Two independent progress axes:</strong> '
        + str(coverage['canonical_implementation_subsets_current'])
        + ' original capabilities have canonical implementation subsets; '
        + str(coverage['comparison_nonzero_original_areas'])
        + ' original common scopes receive positive AreXoN-addition ratings. '
        'Existing CLI/C09/security/documentation primitives can cover part of a common scope '
        'without closing its full original UCF acceptance.</p>')
    unknown_core = [r for r in rows if r['ucf_ids'] and r['arexon_added']['score'] is None]
    unknown_extra = [r for r in rows if not r['ucf_ids'] and r['arexon_added']['score'] is None]
    unknown_section = ('<h3>AreXoN additions with unknown completeness</h3><p>'
        + str(len(unknown_core))+' original scopes have UNKNOWN addition completeness; '
        'these are not established absences. A further '+str(len(unknown_extra))
        + ' extra content/interaction rows have no established additional AreXoN coverage.</p><ul>'
        + ''.join('<li>'+esc(r['id']+' — '+r['name'])+'</li>' for r in unknown_core)+'</ul>')
    installed = ('<p><strong>Actual local product evidence:</strong> '
        '<a href="intensive-02.md">INTENSIVE-02</a>: 55 application files, 307 source tests '
        'normal/optimized, installed BP01–BP05 and 3 new API checks; observed text tasks '
        'on gpt-6.2-sol and gpt-6.3-astra. '
        '<a href="intensive-03.md">INTENSIVE-03</a>: 57 application files, 333 source tests '
        'normal/optimized, installed BP01–BP05 and 4 new CLI checks. '
        'Installation evidence does not automatically raise functional scores or qualify every API. '
        'Both packages remain PARTIAL; final exact-artifact review is separate.</p>')
    if data.get('current_native_delivery'):
        current_report='intelligent-rules.json' if data.get('native_rule_manager_subset') else 'native-library.json'
        installed=('<section id="native-delivery"><h2>Delivered native artifacts and planned expansion</h2>'
            '<p>'+esc(inventory_text(data))+'</p><p><a href="'+current_report+'">Exact current delivery evidence</a> · '
            '<a href="native-library.json">Historical native-library delivery</a> · '
            '<a href="native-ecosystem-coverage.md">All-category ECC associations</a> · '
            '<a href="native-ecosystem-coverage.csv">1644-row source matrix</a></p>'
            '<p>'+esc(rule_mechanism_text(data))+'</p>'
            '<p>Ordinal scores below assess the declared common scopes. Content rows assess bounded '
            'guidance availability, not an executing engine or successful specialist outcomes. '
            'Artifact counts and bounded rule-preparation observations contribute no automatic ordinal credit.</p></section>')
    cohorts = ('<h3>Core mechanisms and extra content/interaction scopes</h3>'
        '<p>Inspect these cohorts separately: adding narrower content rows changes the overall denominator. '
        'Each cell shows bounds; scored-only mean (scored/all).</p><div class="table-scroll" '
        'tabindex="0" aria-label="Separate core and extra feature summaries"><table><thead><tr>'
        '<th scope="col">Cohort</th>'+''.join('<th scope="col">'+esc(arm)+'</th>' for arm in ARMS)
        +'</tr></thead><tbody>')
    for key, title in (('core87','87 original mechanisms'),('extras','17 extra content/interaction scopes')):
        cohorts += '<tr><th scope="row">'+title+'</th>'
        for value in stats[key].values():
            mean = 'UNKNOWN' if value['known_mean'] is None else f'{value["known_mean"]:.1f}%'
            cohorts += (f'<td>{value["lower"]:.1f}–{value["upper"]:.1f}%'
                        +f'<small>{mean} ({value["known"]}/{value["features"]})</small></td>')
        cohorts += '</tr>'
    cohorts += '</tbody></table></div>'
    visual_limit = ('<p class="note"><strong>Verification boundary:</strong> generator arithmetic and '
        'output structure checks are separate from browser rendering, keyboard interaction, and mobile '
        'layout, which remain NOT_RUN for this revision. Earlier static contrast and syntax checks '
        'have historical scope and do not qualify new interactive behavior.</p>')
    document = document.replace('<section id="overview">', '<section id="overview">'+provenance, 1)
    if data.get('current_native_delivery'):
        document=document.replace('<section id="overview">',installed+'<section id="overview">',1)
        document=document.replace('<nav aria-label="Report sections">','<nav aria-label="Report sections"><a href="#native-delivery">Native delivery</a>',1)
        document=document.replace('<section id="categories">',implementation_note+cohorts+'<section id="categories">',1)
    else:
        document=document.replace('<section id="categories">',implementation_note+installed+cohorts+'<section id="categories">',1)
    document = document.replace('<h3>Partial AreXoN additions</h3>', unknown_section+'<h3>Partial AreXoN additions</h3>', 1)
    snapshot = data.get('baseline', {}).get('snapshot_scope')
    snapshot_note = '<p class="muted">'+esc(snapshot)+'</p>' if snapshot else ''
    document = document.replace('<section id="method">', '<section id="method">'+visual_limit+snapshot_note, 1)
    if data.get('current_native_delivery'):
        document=document.replace('no established additional AreXoN coverage.',
            'insufficient additional scope evidence; other content rows now identify bounded installed guidance.')
        document=document.replace('Ordinal scores below assess', 'Methodology '+esc(data['methodology_version'])+'. Ordinal scores below assess')
    return document


def markdown(data, stats):
    """Keep the summary inspectable without requiring browser execution."""
    def metric(value):
        mean = 'UNKNOWN' if value['known_mean'] is None else f"{value['known_mean']:.2f}"
        return f"{value['lower']:.2f}–{value['upper']:.2f}; {mean} ({value['known']}/{value['features']})"
    lines = ['# Functional comparison — Codex, ECC and AreXoN', '',
        'Status: PARTIAL evidence-scoped implementation comparison. This is not the 27-trial performance benchmark.', '',
        data.get('baseline', {}).get('snapshot_scope', 'Evidence scope is recorded in the machine-readable baseline.'), '',
        'A = native Codex; B = the same Codex + ECC; C = the same Codex + AreXoN. '
        'Future C is conditional on completion of all 87 original capabilities. '
        'Each row has one shared scope and equal weight. Inheritance uses MAX, never addition.', '',
        'ECC snapshot: **v2.2.3**, commit `'+data['ecc_source_snapshot']+'`. '
        'Native evidence uses current official documentation captured on 14 December 2026; '
        'it does not certify local CLI v0.177.4, account entitlements or every client surface.', '',
        'Scores are ordinal completeness judgments. UNKNOWN stays null; it contributes only '
        'uncertainty bounds, never a zero point. Scored-only means have different denominators '
        'and cannot establish a ranking. Specialist content breadth is a separate dimension '
        'from runtime mechanisms.', '',
        '| Configuration | Bounds | Scored-only mean | Scored/all | UNKNOWN |',
        '| --- | ---: | ---: | ---: | ---: |']
    if data.get('current_native_delivery'):
        lines[2:2]=['Methodology '+data['methodology_version']+' · evidence snapshot '+data['evidence_snapshot_date']+'.', '',
            inventory_text(data), '',
            '[Exact native-library evidence](native-library.json) · [All-category association report](native-ecosystem-coverage.md) · '
            '[1644-row source matrix](native-ecosystem-coverage.csv)', '',
            'The historical INTENSIVE-03 score snapshot remains in the JSON history. Current ordinal judgments '
            'use explicit bounded implementation evidence; no artifact count is converted into a functional score.', '']
        if data.get('native_rule_manager_subset'):
            lines[2:2]=[rule_mechanism_text(data), '', '[Current 840-entry evidence](daily-codex-qualification.md) · [Historical native-library evidence](native-library.json)', '']
        if data.get('canonical_snapshot'):
            snapshot=data['canonical_snapshot']
            lines[2:2]=['Canonical status/qualification is pinned to [`'+snapshot['source_revision']+'`]('+snapshot['locator']+'). '
                'The register retains 27 NOT_STARTED, 54 IN_PROGRESS and 6 PARTIAL; these statuses are independent of ordinal scope ratings. '
                'Earlier 03 source pins identify immutable historical bytes, never current 840-entry working files.', '']
    for arm, value in stats['whole'].items():
        mean = 'UNKNOWN' if value['known_mean'] is None else f"{value['known_mean']:.2f}"
        lines.append(f"| {arm} | {value['lower']:.2f}–{value['upper']:.2f} | {mean} | {value['known']}/{value['features']} | {value['unknown']} |")
    lines += ['', 'Separate cohorts prevent instruction-topic breadth from hiding the core-mechanism denominator.', '',
        '| Cohort | A | B | C | Future C |', '| --- | ---: | ---: | ---: | ---: |']
    for key, title in (('core87','87 original mechanisms'),('extras','17 extra content/interaction scopes')):
        lines.append('| '+title+' | '+' | '.join(metric(stats[key][arm]) for arm in ARMS)+' |')
    lines += ['', 'Category cells show bounds; scored-only mean (scored/all).', '',
        '| Category | A | B | C | Future C |', '| --- | ---: | ---: | ---: | ---: |']
    for category, arms in stats['categories'].items():
        lines.append('| '+category+' | '+' | '.join(metric(arms[arm]) for arm in ARMS)+' |')
    core = [r for r in data['rows'] if r['ucf_ids']]
    missing = [r for r in core if r['arexon_added']['score'] == 0]
    unknown = [r for r in core if r['arexon_added']['score'] is None]
    if 'alpha_assessment' in data:
        lines += ['', data['alpha_assessment']['scope'], '',
                  'The CSV includes the Alpha classification, native inheritance and AreXoN practical effectiveness for each of the 104 rows.', '']
    lines += ['', '**Separate progress axes:** '+str(data['coverage']['canonical_implementation_subsets_current'])
        +' canonical UCF implementation subsets versus '+str(data['coverage']['comparison_nonzero_original_areas'])
        +' positive original common-scope ratings. Neither means a fully accepted UCF. '
        'CLI/C09/security/documentation primitives may contribute before full capability acceptance.', '',
        '**Actual installed evidence:** [INTENSIVE-02](intensive-02.md) has 55 application files '
        'and 307 normal/optimized source tests; [INTENSIVE-03](intensive-03.md) has 57 application '
        'files and 333 normal/optimized source tests. Both passed their recorded installed '
        'BP01–BP05 checks plus 3/4 new API/CLI checks. Observed gpt-6.2-sol and gpt-6.3-astra '
        'text workflows are not qualification of all model capabilities. Installation metadata '
        'does not automatically upgrade any score. Both package reports remain PARTIAL.', '',
        '**AreXoN additions explicitly absent in the assessed scope ('+str(len(missing))+'):** '
        +', '.join(r['id'] for r in missing)+'. Native capabilities may remain inherited.', '',
        '**AreXoN additions with UNKNOWN completeness ('+str(len(unknown))+'):** '
        +', '.join(r['id'] for r in unknown)+'. Missing proof is not absence. The 17 extra '
        'topic/interaction additions are also UNKNOWN.', '',
        '**Strengths and limits:** native Codex supplies the documented execution/client/model '
        'foundation inherited by both combinations; local version conformance is separate. '
        'ECC supplies concrete specialist guidance and selected lifecycle/memory/hook components; '
        'native activation and task quality are not inferred. AreXoN supplies tested local '
        'typed integrity, context/state/evidence and coordination subsets; platform, distribution '
        'and remaining functional scope are incomplete.', '']
    unique=[field+': '+name for field,names in proven_exclusives(data['rows']).items() for name in names]
    lines += ['**Proven exclusivity:** '+('; '.join(unique) if unique else
        'none established by positive absence evidence in both other components. UNKNOWN cannot prove uniqueness.'), '',
        '**Conditional target:** Future C assumes all original 87 scopes reach their declared '
        'acceptance, while holding today’s native/ECC snapshots fixed. Extra topics do not '
        'automatically become complete; this is neither a release promise nor an implemented score.', '',
        ('The [accepted 27-slot comparison](observed-client-comparison.md) records historical outcomes and exclusions.'
         if historical_comparison_observed(data) else 'A matched task comparison is outside the evidence for this matrix.'), '',
        '**Unexecuted:** visual browser rendering, keyboard interaction '
        'and mobile layout (browser host unavailable). Static HTML/links/contrast and generator '
        'tests are separately recorded, and do not replace those checks.', '',
        '[Interactive report](functional-comparison.html) · [Raw cells](functional-comparison.json) · '
        '[CSV with bounds and qualifications](functional-comparison.csv) · '
        '[Calculated summaries](functional-comparison-summary.json)', '']
    text='\n'.join(lines)
    if data.get('current_native_delivery'):
        start=text.index('**Actual installed evidence:**')
        end=text.index('**AreXoN additions explicitly absent',start)
        current_report='intelligent-rules.json' if data.get('native_rule_manager_subset') else 'native-library.json'
        text=text[:start]+('**Current installed evidence:** the exact wheel and observed checks are recorded above '
            'and in ['+current_report+']('+current_report+'). They qualify integrity and bounded installed '
            'flows, with all-content outcomes UNKNOWN. Earlier INTENSIVE-02/03 receipts remain historical.\n\n')+text[end:]
        text=text.replace('The 17 extra topic/interaction additions are also UNKNOWN.',
            'Extra rows distinguish bounded guidance presence from unknown complete topic scope and specialist outcomes.')
        text=text.replace('and mobile layout (browser host unavailable). Static HTML/links/contrast and generator '
            'tests are separately recorded, and do not replace those checks.',
            'and mobile layout for this revision. Generator and structure checks are separate from historical '
            'contrast or browser evidence and do not replace those checks.')
    return text

def csv_cell(value):
    # Spreadsheet quoting alone does not neutralize formulas in textual cells.
    if type(value) is str and (value.lstrip(' \t\r\n').startswith(('=','+','-','@')) or value.startswith(('\t','\r','\n'))):return "'"+value
    return value

def write(data,directory):
    validate(data);directory.mkdir(parents=True,exist_ok=True);stats=compute(data)
    (directory/'functional-comparison.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    (directory/'functional-comparison-summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    (directory/'functional-comparison.html').write_text(render(data,stats))
    (directory/'functional-comparison.md').write_text(markdown(data,stats))
    with (directory/'functional-comparison.csv').open('w',newline='') as f:
        extra_headers=[key for arm in ARMS for key in (arm+'_lower',arm+'_upper',arm+'_qualification')]
        w=csv.writer(f,lineterminator='\n');w.writerow(['id','category','feature','common_scope','A','B','C','ECC_added','Arexon_added','Future_C',*extra_headers,
            'assessment_axis','native_content_ids','installed_content_outcomes','current_native_artifacts','planned_artifacts','rule_engine_status',
            'canonical_status','canonical_qualification','canonical_revision','alpha_scope','codex_inheritance','arexon_practical_effectiveness',
            'basis_native','basis_ecc','basis_arexon'])
        for r in data['rows']:
            flattened=[]
            for arm, fields in ARMS.items():
                value=combined(r,arm)
                flattened += [value['lower'],value['upper'],' | '.join(r[field].get('qualification','UNSPECIFIED') for field in fields)]
            w.writerow([csv_cell(v) for v in [r['id'],r['category'],r['name'],r['common_scope'],*[label(combined(r,a)['score']) for a in ('A','B','C')],label(r['ecc_added']['score']),label(r['arexon_added']['score']),label(combined(r,'Future C')['score']),*flattened,
                r.get('assessment_axis','BOUNDED_COMMON_FUNCTION_SCOPE'),';'.join(r.get('native_content_ids',[])),r.get('content_outcomes','NOT_APPLICABLE'),
                data.get('current_native_delivery',{}).get('entries','UNKNOWN'),data.get('planned_native_expansion',{}).get('entries','UNKNOWN'),
                data.get('planned_native_expansion',{}).get('rule_engine','UNKNOWN'),
                r['arexon_added'].get('canonical_progress_status','NOT_APPLICABLE'),r['arexon_added'].get('canonical_qualification',{}).get('status','NOT_APPLICABLE'),
                r['arexon_added'].get('canonical_snapshot_revision','NOT_APPLICABLE'),r.get('alpha_scope','NOT_APPLICABLE'),r.get('codex_inheritance','UNKNOWN'),
                r.get('arexon_practical_effectiveness','UNKNOWN'),r['native']['basis'],r['ecc_added']['basis'],r['arexon_added']['basis']]])
    return stats

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,default=ROOT/'docs/reports');a=p.parse_args();print(json.dumps(write(json.loads(a.input.read_bytes()),a.output)['whole'],indent=2))
