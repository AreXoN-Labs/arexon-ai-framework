#!/usr/bin/env python3
"""Maintainer-only exact admitted baseline comparison; no model benchmark or globals.

Use explicit previously reviewed source exports/artifacts, an isolated work root and
external read-only app/runtime protection during measure. Manifest/receipts contain
private local paths and must never be published. This tool is not an admission API.
"""
import sys
sys.dont_write_bytecode=True
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import platform
import statistics
import subprocess


def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('phase',choices=('prepare','measure','cleanup'));p.add_argument('--manifest',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path);args=p.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site):raise ValueError('Use -I -S')
    inputs=json.loads(args.manifest.read_bytes())
    if [v['label'] for v in inputs]!=['BP01','BP02','BP03','BP04']:raise ValueError('Expected four admitted baselines')
    work=args.work.resolve();work.mkdir(exist_ok=True)
    ci=load('admitted_current_ci',Path(__file__).parent/'ci.py');env=ci.load('build').clean_environment(work/'home');(work/'home').mkdir(exist_ok=True)
    if args.phase=='prepare':
        for item in inputs:
            wheel=Path(item['wheel']);raw=wheel.read_bytes()
            if 'sha256:'+hashlib.sha256(raw).hexdigest()!=item['wheel_sha256']:raise ValueError('Baseline digest')
            lifecycle=load('admitted_'+item['label'],Path(item['checkout'])/'tools/lifecycle.py')
            receipt=lifecycle.install(wheel,work/item['label'],item['wheel_sha256'])
            (work/(item['label']+'-receipt.json')).write_text(json.dumps(receipt))
        print('Four owned baselines installed')
        return
    if args.phase=='cleanup':
        for item in inputs:
            lifecycle=load('admitted_'+item['label'],Path(item['checkout'])/'tools/lifecycle.py')
            if lifecycle.uninstall(work/item['label'])['state']!='REMOVED':raise ValueError('Baseline uninstall incomplete')
        print('Four owned baselines removed')
        return
    entries={}
    for item in inputs:
        receipt=json.loads((work/(item['label']+'-receipt.json')).read_bytes())
        expected=[str(Path(sys.executable).absolute()),'-I','-S',str(work/item['label']/'arexon_bootstrap.py')]
        if receipt['qualified_entrypoint']!=expected:raise ValueError('Unqualified entrypoint')
        wheel=Path(item['wheel'])
        if 'sha256:'+hashlib.sha256(wheel.read_bytes()).hexdigest()!=item['wheel_sha256']:raise ValueError('Changed baseline artifact')
        argv=expected+['--format','json','doctor','runtime']
        result=subprocess.run(argv,env=env,capture_output=True,check=True,timeout=30)
        observation=json.loads(result.stdout)['runtime_observation']
        if observation['application_version']!=item['version']:raise ValueError('Wrong baseline version')
        entries[item['label']]=dict(version=item['version'],source_commit=item['source_commit'],wheel_sha256=item['wheel_sha256'],wheel_bytes=Path(item['wheel']).stat().st_size,samples=[],runtime_dependencies=0,argv=argv)
    orders=list(itertools.permutations(('BP01','BP02','BP03','BP04')))
    for order in orders:
        for label in order:
            entry=entries[label];sample=ci.measure(entry['argv'],env)
            if sample['returncode'] or sample['stderr_bytes']:raise ValueError('Measurement failure')
            entry['samples'].append(sample)
    for entry in entries.values():
        del entry['argv'];samples=entry['samples']
        entry['median_wall_ns']=int(statistics.median(v['elapsed_ns'] for v in samples))
        cpu=[v['cpu_user_ns']+v['cpu_system_ns'] for v in samples if v['cpu_user_ns'] is not None]
        entry['median_cpu_ns']=int(statistics.median(cpu)) if cpu else None
        rss=[v['peak_rss_bytes'] for v in samples if v['peak_rss_bytes'] is not None]
        entry['peak_rss_range_bytes']=[min(rss),max(rss)] if rss else None
    output=dict(status='PASS',scope='Foundation CLI runtime inspection only; not the final model/ECC comparative benchmark',python=platform.python_version(),os=platform.system(),architecture=platform.machine(),orders=orders,baseline_results=entries,
                controls='Same exact interpreter/OS/sandbox; one unmeasured warmup per artifact, then24balanced orders (all permutations, six appearances per position); each sample a fresh CLI process. OS cache and external scheduler/load remain uncontrolled; no cold-cache or superiority claim.',
                disk_counter_scope='wait4 ru_inblock/ru_oublock filesystem block operations, not all logical file reads or bytes. Cached reads may contribute zero. Unsupported counters null.',background_processes='No app background service or child process; separate actual runtime audit regression enforces no subprocess/network/writes.',token_usage=None,token_savings='NOT_RUN; no provider/model invoked')
    if args.output is None:raise ValueError('Explicit output required')
    args.output.write_text(json.dumps(output,indent=2)+'\n');print(json.dumps({k:{j:v[j] for j in ('version','median_wall_ns','median_cpu_ns','wheel_bytes')} for k,v in entries.items()},indent=2))


if __name__=='__main__':main()
