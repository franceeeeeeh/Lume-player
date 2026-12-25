"""Run with the runtime interpreter. Optional --egl and --covers."""
import sys
sys.path.insert(0,'runtime')
import pygame as pg
from studies import Study, W, H
from signal_show import Signal, BG
pg.font.init()
surface=pg.Surface((W,H))
gl='--egl' in sys.argv
if gl:
    import moderngl
    ctx=moderngl.create_standalone_context(backend='egl')
    print(ctx.info['GL_RENDERER'])
    fb=ctx.simple_framebuffer((W,H))
    fb.use()
for key in ('signal','gridline','drift'):
    s=Signal() if key=='signal' else Study(1,True,'builtin:'+key)
    if gl:render=s.opengl(ctx)
    frames=set()
    for i in range(6):
        s.go(i)
        s.advance(1.2)
        s.software(surface,s.layer)
        rgb=pg.image.tobytes(surface,'RGB')
        frames.add(hash(rgb))
        if gl:
            fb.clear(*(c/255 for c in BG))
            render(s.layer,(W,H))
            pixels=fb.read(components=3)
            assert ctx.error=='GL_NO_ERROR' and len(set(pixels))>30
            if key!='signal':assert pixels==pg.image.tobytes(surface,'RGB',True)
        if '--covers' in sys.argv and key!='signal':
            if i==0:pg.image.save(pg.transform.smoothscale(surface,(800,450)),'public/'+key+'.jpg')
            pg.image.save(surface,'screens/'+key+str(i)+'.png')
    assert len(frames)==6
    s.keys['r']()
    assert s.index==0
    if key=='gridline':
        before=list(s.samples())
        s.pointer(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1),(426,480))
        s.advance(2)
        assert s.target==10 and list(s.samples())!=before
        s.keys['a']()
        assert s.target==9
    if key=='drift':
        for k,hit in [('a',True),('d',False)]:
            s.keys[k]()
            s.advance(4)
            assert s.index==3 and s.travel==1 and (abs(s.point(1)[1]-301)<=32)==hit
    print(key,'OK')
