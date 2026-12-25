import sys,os,json,time
if os.getenv("LUME_TIMING"):print("runner",time.time_ns(),file=sys.stderr,flush=True)
from importlib.metadata import version
os.environ['PYGAME_HIDE_SUPPORT_PROMPT']='1'
op,path,backend,*opts=sys.argv[1:]
if op=="projects":
    from projects import run
    run(path,backend)
    sys.exit()
if op not in ("play","signal"):
    os.environ["SDL_VIDEODRIVER"]="dummy"
from deck import load,play
if op=='check':
    import pygame,moderngl,glcontext,lume_core
    print('Python '+sys.version.split()[0]+' · Core '+version('lume-core')+' · pygame-ce '+pygame.version.ver+' · ModernGL '+moderngl.__version__+' · glcontext '+version('glcontext'))
elif op=='bench':
    from probe import probe
    probe(backend)
elif op in ("signal","signal-test") and backend in ("cpu","gl","auto") and path in ("builtin:signal","builtin:gridline","builtin:drift"):
    from signal_show import play as show
    show(*map(int,opts or [1,0,60,1]),test=op=="signal-test",backend=backend,kind=path)
elif op=='inspect':
    print(json.dumps(load(path)))
elif op in ('play','test') and backend in ('cpu','auto','gl'):
    play(path,backend,op,*map(int,opts or [1,int(op=="play"),60,1]))
else:
    sys.exit(2)
