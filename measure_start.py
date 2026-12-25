"""Opt-in timing for a local runner. Uses the built-in fixture, never a personal project."""
from pathlib import Path
from time import time_ns
import os,sys,subprocess
root=Path(__file__).resolve().parent
runner=[str(Path(sys.argv[1]).resolve())] if len(sys.argv)>1 else [str(root/'src-tauri/engine/runner')]
if '--source' in sys.argv:runner=[sys.executable,str(root/'runtime/runner.py')]
for command in ['inspect','test']:
    before=time_ns()
    result=subprocess.run(runner+[command,str(root/'runtime/Orbit.lume'),'auto'],env=dict(os.environ,LUME_TIMING='1'),capture_output=True,text=True,timeout=30)
    end=time_ns()
    if result.returncode:sys.exit(result.stderr)
    marks={k:int(v) for k,v in (line.split() for line in result.stderr.splitlines() if line.startswith(('runner ','frame ')))}
    def ms(a,b):return round((b-a)/1e6,1)
    print(command,'process to Python (ms)',ms(before,marks['runner']))
    if command=='inspect':print('inspect total (ms)',ms(before,end))
    else:print('Python to first frame callback (ms)',ms(marks['runner'],marks['frame']))
