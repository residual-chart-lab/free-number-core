"""Run from any directory. Python 3.10+, standard library. No network or writes."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SCRIPTS = ("gaps.py", "reader.py", "two.py", "turn/turn.py", "ring/ring14.py",
           "audit13/check.py")


def main():
    if sys.version_info < (3,10):
        raise SystemExit("Python >= 3.10 is required.")
    manifest = ROOT / "SHA256SUMS"
    if manifest.is_file():
        lines = manifest.read_text(encoding="ascii").splitlines()
        for entry in lines:
            digest,name = entry.split("  ",1)
            path = (ROOT/name).resolve()
            if not path.is_relative_to(ROOT) or sha256(path.read_bytes()).hexdigest()!=digest:
                raise SystemExit("Manifest mismatch: "+name)
        print("PASS manifest:",len(lines),"files",flush=True)
    for script in SCRIPTS:
        print("\n>>",script,flush=True)
        path = ROOT/script
        subprocess.run([sys.executable,"-IB",str(path)],cwd=path.parent,check=True)
    print("\nPASS HARIGANE 14: all six Python checks. Optional UI checks: node test-page.cjs")


if __name__=="__main__":
    main()
