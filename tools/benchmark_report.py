#!/usr/bin/env python3
"""Render supplied observed trials; this tool does not run or authenticate tasks.

Input: {plan, observations, models?}. Default output paths must not exist. Explicit
--replace is for caller-owned generated reports; source fixtures are never edited.
No external assets, scripts, telemetry, browser launch or package dependencies.
"""
import argparse
import html
import importlib.util
import json
from pathlib import Path
import os
import re
import sys
import uuid
from fractions import Fraction

ROOT=Path(__file__).resolve().parents[1]


def _module():
    # Trusted repository report generation, not an installed C09 loading fallback.
    sys.path.insert(0,str(ROOT/'src'))
    from arexon.performance.experiment import Experiment
    return Experiment


def _escape(value):
    return html.escape(str(value),quote=True)


def _unknown(value):
    return 'UNKNOWN' if value is None else _escape(value)


def _seconds(value):
    if value is None:return 'UNKNOWN'
    return str(value//1000000000)+'.'+str((value%1000000000)//1000000).zfill(3)


def _percentage(value):
    if value is None:return 'UNKNOWN'
    return _escape(value)+'%'


def _bar(value):
    if value is None:return '<div class="bar unknown"><span>UNKNOWN</span></div>'
    if not re.fullmatch(r'-?[0-9]+\.[0-9]{2}',str(value)):raise ValueError('Generated percentage required')
    fraction=Fraction(value)
    width=max(0,min(100,int(fraction/2)))
    return '<div class="bar"><i style="width:'+str(width)+'%"></i><span>'+_percentage(value)+'</span></div>'


def render_report(report):
    """Render the detached result of Experiment.report(), with safe text output."""
    sections=[]
    for index,cohort in enumerate(report['cohorts']):
        rows=[]
        for trial in cohort['trials']:
            metrics=trial.get('metrics',{});derived=trial.get('derived',{});quality=trial.get('quality',{})
            quality_text='UNKNOWN' if quality.get('items_total') is None or quality.get('items_passed') is None else str(quality['items_passed'])+'/'+str(quality['items_total'])
            cells=[trial['task_id'],trial['repeat'],trial['arm'],trial['status'],trial.get('difficulty','UNKNOWN'),quality_text,
                   'YES' if derived.get('quality_complete') else 'NO / UNKNOWN',
                   _unknown(metrics.get('input_tokens')),_unknown(metrics.get('cached_input_tokens')),
                   _unknown(metrics.get('uncached_input_tokens')),_unknown(metrics.get('output_tokens')),
                   _unknown(metrics.get('reasoning_output_tokens')),_unknown(metrics.get('total_tokens')),
                   _unknown(derived.get('full_total_tokens')),_seconds(metrics.get('wall_ns'))]
            # Values produced by _unknown are already escaped numeric text; escape
            # all cells again safely (numeric/UNKNOWN contain no HTML entities).
            rows.append('<tr>'+''.join('<td>'+_escape(cell)+'</td>' for cell in cells)+'</tr>')
        comparisons=[]
        for pair in cohort['pairs']:
            metrics=pair['metrics'];comparisons.append('<tr>'+''.join('<td>'+_escape(value)+'</td>' for value in (
                pair['task_id'],pair['repeat'],pair['arm']+' / '+pair['baseline_arm'],pair['status'],pair['outcome'],
                _percentage(metrics.get('total_tokens',{}).get('change_percent')),
                _percentage(metrics.get('full_total_tokens',{}).get('change_percent')),
                _percentage(metrics.get('wall_ns',{}).get('change_percent')),
                ', '.join(pair['diagnostics']) or 'Matched supplied settings'))+'</tr>')
        charts=[];summary_rows=[]
        for summary in cohort['summaries']:
            label=summary['arm']+' relative to '+summary['baseline_arm']
            if summary['group']=='all':
                for name,title in (('full_total_tokens','Complete model cost'),('wall_ns','Task wall time')):
                    median_change=summary['metrics'][name]['median'];percent=None
                    if median_change is not None:
                        value=Fraction(median_change)+100
                        # Already rounded observed median to two decimals.
                        percent=str(value.numerator//value.denominator)+'.'+str((value.numerator%value.denominator)*100//value.denominator).zfill(2)
                    charts.append('<div class="chart"><h4>'+_escape(label+' · '+title)+'</h4>'+_bar(percent)+'<p>'+str(summary['metrics'][name]['observed'])+' qualified pairs; baseline =100% when observed.</p></div>')
            for name in ('total_tokens','full_total_tokens','wall_ns'):
                values=summary['metrics'][name]
                summary_rows.append('<tr>'+''.join('<td>'+_escape(value)+'</td>' for value in (
                    summary['group'],summary['key'] or 'All',label,name,summary['available_pairs'],summary['quality_eligible_pairs'],
                    values['observed'],_percentage(values['mean']),_percentage(values['median']),_percentage(values['minimum']),_percentage(values['maximum'])))+'</tr>')
        sections.append('<section id="cohort-'+str(index)+'"><h2>'+_escape(cohort['model'])+' · reasoning '+_unknown(cohort['reasoning'])+'</h2>'
            '<p>'+str(cohort['planned_trials'])+' planned slots; '+str(cohort['observed_planned_slots'])+' unambiguous observed slots. Statuses: '+_escape(json.dumps(cohort['statuses'],sort_keys=True))+'.</p>'
            '<div class="charts">'+''.join(charts)+'</div>'
            '<h3>All planned trials</h3>'+_table('Trial observations; root/session counters and complete cost stay distinct',
                ('Task','Repeat','Arm','State','Difficulty','Quality items','Quality complete','Input','Cache subset','Uncached input','Output','Reasoning subset','Root total','Complete cost','Wall s'),rows)+
            '<h3>Pair comparisons</h3><p>Negative cost/time change means less observed work. A cost reduction with omitted requirements is a quality loss, not an advantage. Unmatched pairs keep their diagnostics.</p>'+_table('Per-task percentage changes; no matched claim when required settings differ',
                ('Task','Repeat','Comparison','Match','Outcome','Root token Δ','Complete token Δ','Wall Δ','Diagnostics'),comparisons)+
            '<h3>Means, medians and ranges</h3><p>Percentage statistics below use only matched, quality-complete paired observations. Failed, blocked and excluded attempts remain above and in the cost ledger. Parent-only token statistics are explicitly narrower than complete cost.</p>'+_table('Paired percentage changes by task and declared difficulty',
                ('Group','Scope','Comparison','Metric','Available pairs','Quality pairs','Known metric pairs','Mean Δ','Median Δ','Min Δ','Max Δ'),summary_rows)+
            '<details><summary>All metrics and evidence pins for this cohort</summary><pre>'+_escape(json.dumps(cohort,indent=2,ensure_ascii=True))+'</pre></details></section>')
    excluded=[]
    for row in report['unmatched_attempts']:
        excluded.append('<tr>'+''.join('<td>'+_escape(value)+'</td>' for value in (row['attempt_id'],row['task_id'],row['arm'],row['model'],row['status'],_unknown(row['metrics']['total_tokens']),_seconds(row['metrics']['wall_ns'])))+'</tr>')
    return '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>AreXoN observed task comparison</title><style>
:root{color-scheme:dark;--bg:#0b1220;--surface:#131e30;--text:#e5edf8;--muted:#b3c2d8;--accent:#65d9ee;--border:#34435b}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 system-ui,sans-serif}main{max-width:1480px;margin:auto;padding:28px 20px}h1{font-size:clamp(1.7rem,4vw,2.4rem);line-height:1.2}h2{font-size:1.5rem}h3{margin-top:28px}p{color:var(--muted);max-width:110ch}section{margin:32px 0;padding:24px;background:var(--surface);border:1px solid var(--border);border-radius:12px}a{color:var(--accent)}a:focus-visible,summary:focus-visible,.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:3px}.scroll{overflow:auto;max-width:100%;margin:12px 0}table{border-collapse:collapse;min-width:100%;font-size:.875rem;font-variant-numeric:tabular-nums}th,td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--border);white-space:nowrap}th{color:var(--accent)}caption{text-align:left;color:var(--muted);margin:8px 0}.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}.chart{border:1px solid var(--border);border-radius:8px;padding:14px}.chart h4{margin:0 0 12px;font-size:.95rem}.chart p{font-size:.8rem;margin-bottom:0}.bar{height:36px;background:#25334a;position:relative;border-radius:4px;overflow:hidden}.bar i{position:absolute;height:100%;background:#167687}.bar span{position:relative;padding:5px 10px;display:block;font-variant-numeric:tabular-nums}.unknown{background:repeating-linear-gradient(45deg,#25334a,#25334a 8px,#172338 8px,#172338 16px)}pre{font:13px/1.5 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere}summary{cursor:pointer;min-height:44px;padding:12px 0}footer{color:var(--muted);font-size:.875rem}@media(max-width:600px){main{padding:16px 10px}section{padding:16px 12px}}@media print{body{background:white;color:black}section{background:white;border-color:#aaa}p,caption,footer{color:#333}.scroll{overflow:visible}table{font-size:9px}th,td{white-space:normal;padding:4px}.charts{display:block}}
</style></head><body><main><header><p>AreXoN · observed experiments</p><h1>Codex / ECC / AreXoN task comparison</h1><p>Actual observations must be supplied by an authorized runner. This renderer executes no tasks and authenticates no source. UNKNOWN is never replaced with zero. Functional resource counts are separate from task effectiveness.</p></header>
<section><h2>Scope and accounting</h2><p>'''+str(report['planned_trials_per_model'])+''' planned trials per model. Root input includes cached input; output includes reasoning. Root total=input+output only. Agent observations remain separate when overlap is unknown. Complete model cost requires explicit coverage of selection, preparation, tools, agents and review.</p><p>Charts show the median percentage of the observed baseline, limited visually to200%; labels retain actual values. Means/medians/ranges are paired percentage changes, not ratios of unrelated aggregate means. Models and reasoning settings never mix.</p><pre>'''+_escape(json.dumps(report['observed_attempt_cost'],indent=2))+'''</pre></section>
'''+''.join(sections)+'''<section><h2>Excluded/preflight attempts remain visible</h2>'''+_table('Executed unmatched attempts; their cost is retained outside planned slots',('Attempt','Task','Arm','Model','State','Root tokens','Wall s'),excluded)+'''<pre>'''+_escape(json.dumps(report['unmatched_attempt_cost'],indent=2))+'''</pre></section><footer>Supplied observation aggregation only. No superiority, token saving, platform qualification or independent review is established by rendering this report. Offline original HTML; no external assets or tracking.</footer></main></body></html>'''


def _table(caption,headers,rows):
    return '<div class="scroll" tabindex="0"><table><caption>'+_escape(caption)+'</caption><thead><tr>'+''.join('<th scope="col">'+_escape(value)+'</th>' for value in headers)+'</tr></thead><tbody>'+(''.join(rows) if rows else '<tr><td colspan="'+str(len(headers))+'">No observed pairs / UNKNOWN</td></tr>')+'</tbody></table></div>'


def build(payload):
    if type(payload) is not dict or set(payload) not in ({'plan','observations'},{'plan','observations','models'}):raise ValueError('Expected plan/observations/models')
    observations=payload['observations']
    if type(observations) is not list:raise ValueError('Observed attempts list required')
    experiment=_module()(payload['plan'],models=payload.get('models',[]))
    for row in observations:experiment.add(row)
    report=experiment.report()
    return report,render_report(report)


def _read_input(path, *, maximum=1048576):
    """Bound the read itself on one open handle, including files that grow."""
    with path.open('rb') as stream:
        source=stream.read(maximum+1)
    if not 0<len(source)<=maximum:raise ValueError('Bounded observation JSON required')
    return source


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--input',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--json-output',type=Path);parser.add_argument('--replace',action='store_true');args=parser.parse_args()
    from arexon.contracts.validation import strict_json
    source=_read_input(args.input)
    report,rendered=build(strict_json(source));json_target=args.json_output or args.output.with_suffix('.json')
    targets={args.output:rendered.encode(),json_target:(json.dumps(report,indent=2,ensure_ascii=True)+'\n').encode()}
    if len(targets)!=2 or len({path.resolve() for path in targets})!=2 or args.input.resolve() in {path.resolve() for path in targets}:raise ValueError('Distinct output paths required')
    for path in targets:
        if path.is_symlink() or path.exists() and not args.replace:raise ValueError('Output exists; preserve owner edits or explicitly replace generated report')
        if not path.parent.is_dir():raise ValueError('Existing output parent required')
    for path,raw in targets.items():
        if args.replace:
            temporary=path.with_name('.'+path.name+'.'+uuid.uuid4().hex+'.tmp')
            with temporary.open('xb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
            os.replace(temporary,path)
        else:
            with path.open('xb') as stream:stream.write(raw)
    print(json.dumps(dict(status='RENDERED_SUPPLIED_OBSERVATIONS',observed_attempts=report['observed_attempts'],planned_trials_per_model=report['planned_trials_per_model'])))
    return 0


if __name__=='__main__':
    sys.path.insert(0,str(ROOT/'src'))
    try:raise SystemExit(main())
    except (ValueError,OSError) as error:
        print(json.dumps(dict(status='FAILED',error_class=type(error).__name__,reason='Invalid supplied report data or output ownership conflict')));raise SystemExit(1)
