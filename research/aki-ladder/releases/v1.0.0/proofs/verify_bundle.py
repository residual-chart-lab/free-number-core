"""Run the packaged checks. Optional --lean and --baseline. No file writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
BASE = ROOT/'baseline'
V1 = BASE/'research'/'aki-ladder'


def require(flag, what):
    if not flag:
        raise ArithmeticError(what)


def checksums(folder):
    paths = set()
    for line in (folder/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        digest, name = line.split('  ',1)
        f = (folder/name).resolve()
        require(f.is_relative_to(folder) and f not in paths, name)
        require(hashlib.sha256(f.read_bytes()).hexdigest()==digest, 'checksum '+name)
        paths.add(f)
    print('Verified',len(paths),'files in',folder.name,flush=True)


def run_python(folder, *args):
    print('Running',*args,flush=True)
    result = subprocess.run([sys.executable,'-IB',*args],cwd=folder,check=True,
                            text=True,encoding='utf-8',stdout=subprocess.PIPE)
    if args[0]!='path_audit.py':
        print(result.stdout.rstrip().splitlines()[-1],flush=True)
    return result.stdout


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--lean',action='store_true',help='also run installed Lean')
    p.add_argument('--baseline',action='store_true',help='also run the archived authors’ programs')
    options = p.parse_args()
    checksums(ROOT)
    checksums(BASE)
    audit = json.loads(run_python(ROOT,'path_audit.py','6'))
    require(audit==json.loads((ROOT/'report.json').read_text(encoding='utf-8')), 'audit results')
    old = json.loads((V1/'tables.json').read_text(encoding='utf-8'))['by_length']
    for row in audit:
        ref = old[str(row['n'])]
        require(row['layer_dims']==ref['grade_dimensions'] and
                row['layer_spins']==ref['spin_multiplicities'],'v1 comparison')
    print('Length 1..6: independent dimensions and spin counts match v1',flush=True)
    run_python(ROOT,'check_monogenic.py','6')
    run_python(ROOT,'empty_check.py')
    run_python(ROOT,'check_trials.py')
    run_python(ROOT,'optimal.py')
    if options.baseline:
        run_python(V1,'verify.py')
        run_python(V1,'signs.py')
        run_python(V1,'jump.py','--test')
        run_python(BASE/'supplement','rank_audit.py','6')
        run_python(BASE/'supplement','economy.py','6')
    if options.lean:
        env = dict(os.environ)
        env.setdefault('ELAN_TOOLCHAIN','leanprover/lean4:v4.31.0')
        for arg in ('--version','Seven.lean','Axes.lean'):
            subprocess.run(['lean',arg],cwd=ROOT,check=True,env=env)
    print('PASS', 'baseline='+str(options.baseline), 'lean='+str(options.lean))


if __name__=='__main__':
    main()
