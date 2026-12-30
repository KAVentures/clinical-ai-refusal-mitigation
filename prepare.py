"""Install only the frozen public study inputs. No model calls."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
REV = '78c3d4fdc598ea21cd232630540f28085de42806'
URL = 'https://github.com/KAVentures/Clinical-refusal-safety-net.git'


def main():
    pins = json.loads((ROOT/'inputs.json').read_text())
    with tempfile.TemporaryDirectory() as tmp:
        if len(sys.argv)>1:
            repo = sys.argv[1]
        else:
            repo = tmp
            subprocess.run(['git','init','-q',repo],check=True)
            subprocess.run(['git','-C',repo,'fetch','--depth=1',URL,REV],check=True)
        for name,expected in pins.items():
            data = subprocess.check_output(['git','-C',repo,'show',REV+':'+name])
            if hashlib.sha256(data).hexdigest()!=expected:
                raise SystemExit('Unexpected source bytes: '+name)
            dest = ROOT/name
            if dest.exists() and dest.read_bytes()!=data:
                raise SystemExit('Existing file differs: '+name)
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists():
                dest.write_bytes(data)
    print('Verified public study inputs')


if __name__=='__main__':
    main()
