import json, re, math
from pathlib import Path

def check(ok):
    if not ok:
        raise ValueError("Documento Lume v1 non valido")

def load(path):
    import os,stat
    from contextlib import ExitStack
    path = Path(path).absolute()
    check('..' not in path.parts and path.suffix.lower()=='.lume')
    if os.name!='posix':
        check(path.resolve()==path and path.is_file())
        with path.open('rb') as f:
            return decode(f.read(65537))
    with ExitStack() as stack:
        parent=None
        for part in path.parts[:-1]:
            parent=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent)
            stack.callback(os.close,parent)
        fd=os.open(path.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
        stack.callback(os.close,fd)
        info=os.fstat(fd)
        check(stat.S_ISREG(info.st_mode) and info.st_nlink==1 and info.st_size<=65536)
        with os.fdopen(fd,'rb',closefd=False) as f:
            return decode(f.read(65537))

def decode(raw):
    check(len(raw)<=65536)
    d=json.loads(raw.decode())
    check(set(d)=={'version','title','assets','scenes'} and type(d['version']) is int and d['version']==1)
    def label(t,n):
        check(type(t)==str and 0<len(t)<=n and t.isprintable())
    label(d['title'],40)
    assets=d['assets']
    check(type(assets)==dict and 1<=len(assets)<=16)
    for k,v in assets.items():
        check(re.fullmatch('[a-z]{1,20}',k) and set(v)=={'color','radii'})
        check(re.fullmatch('#[0-9a-fA-F]{6}',v['color']))
        r=v['radii']
        check(type(r)==list and 1<=len(r)<=10 and all(type(i)==int and 40<=i<=250 for i in r))
    check(type(d['scenes'])==list and 1<=len(d['scenes'])<=40)
    for row in d['scenes']:
        check(type(row)==list and len(row)==4)
        title,sub,key,a=row
        label(title,14)
        label(sub,38)
        check(key in assets and type(a)==int and 10<=a<=90)
    return d

def points(asset,angle,time):
    for j,r in enumerate(asset['radii']):
        t=time*.45+j*.08
        for i in range(112):
            u=i*math.pi/56
            x=r*math.cos(u)
            y=r*math.sin(u)*math.sin(math.radians(angle+j*2))
            yield 945+x*math.cos(t)-y*math.sin(t),360+x*math.sin(t)+y*math.cos(t),.35+.65*(1+math.cos(u-time+j*.3))/2

def play(path,backend,mode,start,full,fps,hints):
    import pygame as pg
    import os
    en=os.getenv("LUME_LANG","en")=="en"
    from lume_core import Scene,Rect,Text,run
    from time import perf_counter
    d=load(path)
    rows=d['scenes']
    check(1<=start<=len(rows) and fps in (30,60))
    class Show(Scene):
        blank=False
        number=""
        def advance(self,dt):
            if not self.blank:super().advance(dt)
        index=0
        time=0
        def go(self,n):
            self.index=max(0,min(n,len(rows)-1))
            title,sub,key,a=rows[self.index]
            self.asset=d['assets'][key]
            self.animate(self,.85,angle=a)
            for i,text in enumerate(self.labels):
                self.animate(text,.45,alpha=float(i//2==self.index))
            self.counter.value=f'L U M E      /      {self.index+1:02}     —     {len(rows):02}'
        def update(self,dt):
            self.time+=dt
            for dot,(x,y,b) in zip(self.dots,points(self.asset,self.angle,self.time)):
                dot.x,dot.y,dot.alpha=x,y,b
    s=Show('#080f21')
    s.angle=rows[start-1][3]
    s.counter=s.add(Text('',80,76,26,'#8ebaff'))
    s.labels=[]
    for title,sub,*_ in rows:
        s.labels.extend([s.add(Text(title,80,282,76,alpha=0)),s.add(Text(sub,80,380,30,'#becce5',alpha=0))])
    s.add(Text('Space   Next       ←   Back       B   Blackout      # + Enter   Go      A / D   Tilt       Esc   Exit' if en else 'Spazio   Avanti       ←   Indietro       B   Nero      N° + Invio   Vai      A / D   Inclina       Esc   Esci',80,630,22,'#9baecf'))
    groups={}
    for key,asset in d['assets'].items():
        groups[key]=[Rect(0,0,6,6,asset['color'],radius=3) for _ in points(asset,0,0)]
    def jump(n):
        if s.blank:return
        s.number=""
        s.go(n)
        s.dots=groups[rows[s.index][2]]
        s.nodes=[s.counter,*s.labels,help_text,*s.dots]
    help_text=s.nodes[-1]
    help_text.alpha=float(hints)
    jump(start-1)
    def blackout():
        if s.blank:
            s.nodes=s.saved
            s.background='#080f21'
        else:
            s.saved=s.nodes
            s.nodes=[]
            s.background='#000000'
        s.blank=not s.blank
    def digit(k):
        if s.blank:return
        s.number=(s.number+k)[-2:]
        s.counter.value=('Go to scene' if en else 'Vai alla scena')+f'   {s.number}   /   {len(rows)}'
    def confirm():
        if not s.number:jump(s.index+1)
        elif 1<=int(s.number)<=len(rows):jump(int(s.number)-1)
        else:jump(s.index)
    for i in range(10):
        s.bind(str(i),lambda i=i:digit(str(i)))
    s.bind('return',confirm)
    s.bind('backspace',lambda:jump(s.index))
    s.bind('b',blackout)
    s.bind('home',lambda:jump(0))
    s.bind('end',lambda:jump(len(rows)-1))
    for k,delta in [('space',1),('right',1),('left',-1),('page down',1),('page up',-1)]:
        s.bind(k,lambda delta=delta:jump(s.index+delta))
    for k,delta in [('a',-20),('d',20)]:
        s.bind(k,lambda delta=delta:not s.blank and s.animate(s,.35,angle=s.angle+delta))
    samples=[]
    clock=pg.time.Clock()
    last={}
    def frame(renderer):
        if not last and os.getenv("LUME_TIMING"):
            import time,sys
            print("frame",time.time_ns(),file=sys.stderr,flush=True)
        ctx=getattr(renderer,'ctx',None)
        last['engine']='GL' if ctx else 'CPU'
        last['fallback']=not ctx and backend=='auto'
        if fps==30:clock.tick(30)
        if mode=="play":return
        if ctx:ctx.finish()
        samples.append(perf_counter())
        n=len(samples)
        if n==1:assert s.index==start-1 and bool(help_text.alpha)==bool(hints)
        if n==6:
            assert s.blank
            s.frozen=s.time
            if not ctx:assert not any(renderer.screen.get_at((80,80))[:3])
        if n==10:assert s.time==s.frozen and s.index==start-1
        if n==15:assert not s.blank and s.index==len(rows)-1
        if n==22:assert s.index==0
        keys={5:pg.K_b,7:pg.K_LEFT,10:pg.K_b,12:pg.K_END,17:pg.K_1,18:pg.K_RETURN,25:pg.K_SPACE,35:pg.K_LEFT,60:pg.K_a}
        if n in keys:pg.event.post(pg.event.Event(pg.KEYDOWN,key=keys[n]))
        if n==90:
            assert s.index==0
            print(f'{75/(samples[-1]-samples[14]):.1f} fps · limite {fps}')
            pg.event.post(pg.event.Event(pg.QUIT))
    run(s,backend=backend,fullscreen=bool(full),after_draw=frame,title=d['title'])
    print(json.dumps(last))
