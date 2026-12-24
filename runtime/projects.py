"""Directory-relative operations. No generic read/write command is exposed."""
import os, sys, stat, json
from contextlib import ExitStack
from deck import decode

def require(ok):
    if not ok:
        raise ValueError('Percorso o documento non ammesso')

def parts(path):
    result = path.split('/') if path else []
    for name in result:
        require(name.isprintable() and name.strip()==name and not name.startswith('.')
                and not any(c in name for c in ':\\') and len(name.encode())<=255)
    return result

def manage(root, action, source='', target=''):
    require(os.path.isabs(root) and os.path.realpath(root)==root)
    with ExitStack() as stack:
        def directory(base, steps):
            fd = base
            for step in steps:
                fd=os.open(step,os.O_RDONLY|os.O_NOFOLLOW|os.O_DIRECTORY,dir_fd=fd)
                stack.callback(os.close,fd)
            return fd
        def regular(info,name):
            return stat.S_ISREG(info.st_mode) and info.st_nlink==1 and name.lower().endswith('.lume') and info.st_size<=65536
        def read(fd,name):
            require(regular(os.stat(name,dir_fd=fd,follow_symlinks=False),name))
            with os.fdopen(os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd),'rb') as f:
                require(regular(os.fstat(f.fileno()),name))
                data=f.read(65537)
                decode(data)
                return data
        base=directory(None,['/']+root.strip('/').split('/'))
        require(action=="import" and len(parts(target))==1)
        dst,new=base,target
        if action=="import":
            require(os.path.isabs(source) and os.path.realpath(source)==source and new.lower().endswith('.lume'))
            data=read(None,source)
            with os.fdopen(os.open(new,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=dst),'wb') as f:
                f.write(data)

def run(root,request):
    try:
        print(json.dumps(manage(root,*json.loads(request))))
    except FileExistsError:
        sys.exit('Importazione annullata. Esiste già un file con questo nome. Aprilo oppure rinomina la copia da importare.')
    except Exception:
        sys.exit('Operazione non consentita. Controlla percorso, permessi e contenuto Lume della cartella.')
