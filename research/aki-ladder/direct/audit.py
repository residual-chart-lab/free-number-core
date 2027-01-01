"""Check the supplied files, then rerun mathematical tests (optional Node UI tests)."""
from pathlib import Path
import argparse
import hashlib
import subprocess
import sys
import shutil

ROOT=Path(__file__).resolve().parent
TESTS=[('verify.py',),('crosscheck.py',),('digit.py','--test'),('followup.py',),
       ('span/span.py','--test'),('span/skip.py','--test'),('history/repeat.py','--test')]

def check_files():
    lines=(ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    names=set()
    for line in lines:
        expected,name=line.split('  ',1)
        path=(ROOT/name).resolve()
        if ROOT not in path.parents or name in names:
            raise SystemExit('bad manifest entry: '+name)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise SystemExit('file differs from the release copy: '+name)
        names.add(name)
    needed={x[0] for x in TESTS}|{'point.py','ordinal.py','jump.py','witnesses.json',
                                  'direct.html','digit.html','test-page.cjs','test-digit.cjs'}
    if not names>=needed:
        raise SystemExit('missing entries in SHA256SUMS')
    print('PASS file checksums:',len(names),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ui',action='store_true',help='also test both demos with Node.js')
    p.add_argument('--tests-only',action='store_true',help='skip manifest comparison after edits')
    args=p.parse_args()
    if not args.tests_only:
        check_files()
    for file,*more in TESTS:
        print('\n==',file,flush=True)
        subprocess.run([sys.executable,'-IB',str(ROOT/file),*more],cwd=ROOT,check=True)
    if args.ui:
        node=shutil.which('node')
        if not node:
            raise SystemExit('Node.js is required with --ui')
        for name in ('test-page.cjs','test-digit.cjs'):
            print('\n==',name,flush=True)
            subprocess.run([node,str(ROOT/name)],cwd=ROOT,check=True)
    print('\nPASS all requested checks')

if __name__=='__main__':
    main()
