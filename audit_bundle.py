"""Build-time only. Inspect both Mach-O executables and binaries in the frozen archive."""
from pathlib import Path
import sys,subprocess,plistlib,tempfile
from PyInstaller.archive.readers import CArchiveReader

bundle=Path(sys.argv[1]).resolve()
info=plistlib.loads((bundle/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier']=='it.lume.player'
assert any('it.lume.presentation' in d.get('LSItemContentTypes',[]) or 'lume' in d.get('CFBundleTypeExtensions',[]) for d in info['CFBundleDocumentTypes'])
assert any(item['UTTypeIdentifier']=='it.lume.presentation' for item in info['UTExportedTypeDeclarations'])
runner=bundle/'Contents/Resources/engine/runner'
def audit(path,label):
    subprocess.run(['lipo','-verify_arch','arm64',str(path)],check=True)
    lines=subprocess.check_output(['otool','-L',str(path)],text=True).splitlines()
    print(label)
    for line in lines[1:]:
        lib=line.strip().split(' (compatibility')[0]
        if not lib or lib.endswith(':'):continue
        print(' ',lib)
        if not lib.startswith(('/System/Library/','/usr/lib/','@loader_path/','@executable_path/','@rpath/')):
            raise RuntimeError(f'Dipendenza esterna da verificare in {label}: {lib}')
audit(bundle/'Contents/MacOS'/info['CFBundleExecutable'],'Player')
audit(runner,'runner')
reader=CArchiveReader(str(runner))
count=0
with tempfile.TemporaryDirectory() as tmp:
    for key,entry in reader.toc.items():
        if entry[-1]!='b':continue
        payload=reader.extract(key)
        f=Path(tmp)/'binary'
        f.write_bytes(payload)
        if 'Mach-O' in subprocess.check_output(['file','-b',str(f)],text=True):
            audit(f,key)
            count+=1
assert count>0,'Nessuna libreria esaminata'
print(count,'binari interni')
