"""Finite diagnostic work. No SDL display, event loop, or window."""
from time import perf_counter
from statistics import median
import sys

def probe(kind):
    if kind == 'cpu':
        import pygame as pg
        surface = pg.Surface((640,360))
        def draw():
            surface.fill('#101522')
            for i in range(300):
                pg.draw.circle(surface, '#568aff', (i*37%640,i*73%360), 4)
        name = 'CPU · pygame Surface'
        def valid():
            return surface.get_at((0,0))[:3] == (86,138,255)
    elif kind == 'gl':
        import moderngl as gl
        ctx = gl.create_standalone_context(require=330, **({'backend':'egl'} if sys.platform.startswith('linux') else {}))
        fbo = ctx.simple_framebuffer((640,360))
        fbo.use()
        program = ctx.program(vertex_shader="""#version 330
        void main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
        gl_Position=vec4(v*2.-1.,0.,1.);}""", fragment_shader="""#version 330
        out vec4 color; void main(){color=vec4(0.,1.,0.,1.);}""")
        vao=ctx.vertex_array(program,[])
        def draw():
            fbo.clear()
            vao.render(vertices=3)
            ctx.finish()
        name='GL · '+ctx.info['GL_RENDERER']+' · '+ctx.info['GL_VERSION']
        def valid():
            return fbo.read(viewport=(50,50,1,1))==bytes([0,255,0])
    else:
        raise ValueError('Backend non supportato')
    times=[]
    for _ in range(35):
        start=perf_counter()
        draw()
        times.append((perf_counter()-start)*1000)
    if not valid():
        raise RuntimeError('Pixel di controllo errato')
    print(f'{name} · mediana {median(times[5:]):.3f} ms · 30 campioni')
