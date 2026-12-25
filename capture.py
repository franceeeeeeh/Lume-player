"""Capture the built-in layer via an offscreen GL context."""
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"]="1"
import pygame as pg,moderngl as gl,sys
sys.path.insert(0,'runtime')
from signal_show import Signal,W,H,BG
pg.font.init()
ctx=gl.create_standalone_context(backend='egl',require=330)
print(ctx.info['GL_RENDERER'],file=sys.stderr)
f=ctx.simple_framebuffer((W,H));f.use()
s=Signal(hints=False)
draw=s.opengl(ctx)
for n in range(384):
    if n in [48,109,163,220,319]:s.go(s.index+1)
    if n==250:s.turn(-1.18)
    if n==283:s.turn(.83)
    s.update(1/24)
    f.clear(*(v/255 for v in BG))
    draw(s.layer,(W,H))
    sys.stdout.buffer.write(f.read(components=3,alignment=1))
