"""HARIGANE 17. Offline verification, Python 3.10+."""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys

root=Path(__file__).resolve().parent

def audit():
    n=0
    for line in (root/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('digest mismatch: '+name)
        n+=1
    print('PASS SHA256SUMS',n,flush=True)
    for module in ('meter','center','seven','port','source','drift','collision','window'):
        subprocess.run([sys.executable,'-IB',str(root/(module+'.py'))],cwd=root,check=True)
    print('PASS HARIGANE 17 | mathematical checks complete')

if __name__=='__main__':
    audit()
