import tempfile,sys
from pathlib import Path
sys.path.insert(0,'runtime')
from projects import manage
with tempfile.TemporaryDirectory() as d:
    root=Path(d).resolve()
    for f in [Path("runtime/Orbit.lume")]:
        data=f.read_bytes()
        manage(str(root),"import",str(f.resolve()),f.name)
        for op,target in [('import',f.name),('import','../escape.lume'),('move','x.lume'),('mkdir','abc'),('list','')]:
            try:manage(str(root),op,str(f.resolve()),target)
            except (ValueError, FileExistsError):pass
            else:raise AssertionError(op)
        assert (root/f.name).read_bytes()==data==f.read_bytes()
print("PASS")
