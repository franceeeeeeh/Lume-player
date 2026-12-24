import subprocess,tempfile,json
from pathlib import Path
r=Path('src-tauri/engine/runner').resolve()
def run(cmd,path='@'):
    return subprocess.run([r,cmd,path,'auto'],capture_output=True,text=True,timeout=25)
result=run("check")
if result.returncode: raise SystemExit(f"Verifica runtime fallita ({result.returncode})\nstdout: {result.stdout}\nstderr: {result.stderr}")
assert json.loads(run('inspect',Path('runtime/Orbit.lume').resolve()).stdout)==json.loads(Path('demo.json').read_text())
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp).resolve()/'file.lume'
    raw=Path('demo.json').read_bytes()
    for v in [raw.replace(b'242',b'500'),raw.replace(b'"blu":',b'"../blu":'),b' '*65537,b'print(123)',raw.replace(b'version":1',b'version":2')]:
        f.write_bytes(v)
        assert run('inspect',f).returncode
    f.write_bytes(raw)
    assert run('inspect',f).returncode==0
    assert run('unknown',f).returncode
print('OK')
