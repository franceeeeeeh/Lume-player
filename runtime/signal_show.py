"""Signal • trusted built-in scene. No parameters come from a document."""
from math import sin, cos, tau
from pathlib import Path
from functools import lru_cache
import os,json
import pygame as pg
from lume_core import Layer,Scene,run

ROOT=Path(__file__).resolve().parent
W,H=1280,720
BG=(5,9,18)
ICE=(241,247,255)
MINT=(102,242,224)
SILVER=(164,183,211)
STATES=[
# center, scale, traces, closure, rotation, tilt
 (893,354,.99,1,1,.1,.54),
 (868,369,.87,0,0,0,0),
 (860,367,.94,1,0,0,0),
 (887,361,1,1,1,.45,.35),
 (640,350,1.22,1,1,1.45,.72),
 (953,362,.74,1,1,2.72,.34),
]
COPY=[
 ('01   /   LUME PLAYER','Signal','A live study in motion.'),
 ('02   /   SAMPLE','One signal.','A synthetic wave, sampled over time.'),
 ('03   /   LAYER','Many phases.','Shift each trace a little further in time.'),
 ('04   /   TRANSFORM','Into depth.','Join the ends. Turn the wave in space.'),
 ('05   /   LIVE','',''),
 ('06   /   LUME PLAYER','Lume','Present in real time.'),
]

@lru_cache(maxsize=12)
def face(size):
    return pg.font.Font(str(ROOT/'InterMedium.ttf'),size)

def mix(a,b,f):
    return a+(b-a)*f

class Signal(Scene):
    def __init__(self,start=1,hints=True):
        super().__init__(BG)
        self.index=start-1
        self.state=self.origin=STATES[self.index]
        self.opacity=[float(i==self.index) for i in range(6)]
        self.initial=self.opacity[:]
        self.elapsed=2
        self.clock=self.spin=self.pitch=self.goal=self.goal_y=0.
        self.blank=False
        self.hints=hints
        self.layer=self.add(Layer(0,0,self.software,self.opengl))
        for key in ('right','space'):self.bind(key,lambda:self.go(self.index+1))
        self.bind('left',lambda:self.go(self.index-1))
        self.bind('home',lambda:self.go(0))
        self.bind('end',lambda:self.go(5))
        for i in range(6): self.bind(str(i+1),lambda i=i:self.go(i))
        self.bind('b',self.black)
        self.bind('r',self.reset)
        self.bind('a',lambda:self.turn(-.44))
        self.bind('d',lambda:self.turn(.44))
        self.pointer=self.drag

    def black(self):
        self.blank=not self.blank
        self.layer.alpha=float(not self.blank)
        self.background='#000000' if self.blank else BG

    def reset(self):
        self.goal=self.goal_y=0.
        self.go(0)

    def drag(self,e,pos):
        if pos and e.type==pg.MOUSEMOTION and e.buttons[0] and self.index in (3,4):
            self.turn(e.rel[0]*.009)
            self.goal_y=max(-1.3,min(1.3,self.goal_y+e.rel[1]*.008))

    def turn(self,angle):
        if self.index in (3,4):self.goal+=angle

    def go(self,i):
        if self.blank or i==self.index or not 0<=i<6:return
        self.origin=self.state
        self.initial=self.opacity[:]
        self.index=i
        self.elapsed=0

    def update(self,dt):
        if self.blank:return
        self.clock+=dt
        self.elapsed+=dt
        f=min(1,self.elapsed/1.08)
        f=f*f*f*(10-15*f+6*f*f)
        self.state=tuple(mix(a,b,f) for a,b in zip(self.origin,STATES[self.index]))
        self.opacity=[mix(a,float(i==self.index),f) for i,a in enumerate(self.initial)]
        self.spin=mix(self.spin,self.goal,min(1,dt*9))
        self.pitch=mix(self.pitch,self.goal_y,min(1,dt*9))

    def params(self):
        x,y,s,q,k,r,p=self.state
        return (x,y,s,q,k,r+self.spin+.17*self.clock,p+self.pitch+.13*sin(.62*self.clock),self.clock)

    def overlay(self):
        ui=pg.Surface((W,H),pg.SRCALPHA)
        def text(label,x,y,size,color=ICE,a=1):
            if not label or a<.01:return
            img=face(size).render(label,True,color)
            img.set_alpha(round(a*255))
            ui.blit(img,(round(x),round(y)))
        for x in (78,91):
            pg.draw.polygon(ui,MINT,[(x,62),(x+11,41),(x+19,41),(x+8,62)])
        text('Lume',124,36,25)
        text('S I G N A L     /     0'+str(self.index+1),1056,42,15,SILVER)
        for i,(tag,title,body) in enumerate(COPY):
            a=self.opacity[i]
            if a<.01:continue
            if i!=4:
                dy=round((1-a)*22)
                text(tag,80,233+dy,16,MINT,a)
                text(title,74,258+dy,132 if i in (0,5) else 71,ICE,a)
                text(body,80,(436 if i in (0,5) else 368)+dy,26 if i in (0,5) else 21,SILVER,a)
            else:
                text('LIVE   /   3D',80,575,17,MINT,a)
                text('Drag to rotate',80,603,27,ICE,a)
            if i==1:
                for j in range(5):
                    xx=868+int((j/4-.5)*640*.87)
                    text(str(j*25)+'%',xx-11,531,15,SILVER,a)
                    pg.draw.line(ui,(*SILVER,int(95*a)),(xx,510),(xx,517))
                pg.draw.line(ui,(*SILVER,int(95*a)),(590,510),(1146,510))
                text('NORMALIZED TIME',791,565,14,SILVER,a)
        for j,a in enumerate(self.opacity):
            pg.draw.rect(ui,(*MINT,int(50+205*a)),(80+j*39,666,31,3))
        if self.hints:
            text('←  →   Scenes        A / D   Rotate        R   Reset        Esc   Exit',726,655,16,SILVER)
        return ui

    def software(self,screen,node):
        x,y,s,q,k,r,p,t=self.params()
        cr,sr,cp,sp=cos(r),sin(r),cos(p),sin(p)
        for j in range(40 if q>.005 else 1):
            v=j/39
            pts=[]
            for i in range(145):
                u=i/144
                a=u*tau
                b=a*3-t*.7+v*q*3.6
                w=sin(b)
                radius=192+70*w
                X,Y,Z=radius*cos(a*2),radius*sin(a*2),97*cos(b)+80*(v-.5)*q
                U,V=X*cr-Z*sr,Z*cr+X*sr
                depth=V*cp+Y*sp
                z=850/(920-depth)
                pts.append((x+s*mix((u-.5)*640,U*z,k),y+s*mix(w*87+(v-.5)*q*190,(Y*cp-V*sp)*z,k)))
            c=(72+int(52*v),110+int(129*v),250-int(29*v))
            if j:c=tuple(int(mix(b,h,q)) for b,h in zip(BG,c))
            pg.draw.aalines(screen,c,False,pts)
            if j==0 or q>.5:pg.draw.circle(screen,ICE,pts[int((t*.19+v*.24)%1*144)],2)
        screen.blit(self.overlay(),(0,0))

    def opengl(self,ctx):
        import moderngl as gl
        shader=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
        mesh=ctx.vertex_array(shader,[])
        flat=ctx.program(vertex_shader=QUAD,fragment_shader=BLIT)
        quad=ctx.vertex_array(flat,[])
        tex=ctx.texture((W,H),4)
        def render(node,size):
            ctx.enable(gl.BLEND)
            shader['placement'].value=self.params()[:4]
            shader['motion'].value=self.params()[4:]
            ctx.blend_func=gl.SRC_ALPHA,gl.ONE
            mesh.render(gl.TRIANGLES,vertices=6*256,instances=80)
            ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            tex.write(pg.image.tobytes(self.overlay(),'RGBA'))
            tex.use(0)
            quad.render(gl.TRIANGLE_STRIP,vertices=4)
        return render

VERT="""#version 330
uniform vec4 placement, motion;
out vec4 light;
out float edge;
vec3 point(float u,float v){
 float a=u*6.2831853,q=placement.w,k=motion.x,r=motion.y,p=motion.z;
 float b=a*3.-motion.w*.7+v*q*3.6,w=sin(b);
 vec3 h=vec3((192.+70.*w)*vec2(cos(a*2.),sin(a*2.)),97.*cos(b)+80.*(v-.5)*q);
 h.xz=mat2(cos(r),sin(r),-sin(r),cos(r))*h.xz;
 h.yz=mat2(cos(p),sin(p),-sin(p),cos(p))*h.yz;
 vec2 graph=vec2((u-.5)*640.,w*87.+(v-.5)*q*190.);
 return vec3(placement.xy+placement.z*mix(graph,h.xy*850./(920.-h.z),k),h.z*k);
}
void main(){
 int i=gl_VertexID/6,c=gl_VertexID%6;
 float v=float(gl_InstanceID)/79.,u=float(i)/256.;
 vec3 a=point(u,v),b=point(u+1./256.,v);
 vec2 d=normalize(b.xy-a.xy+vec2(.00001));
 bool endPt=c==1||c==2||c==4;
 vec3 pos=endPt?b:a;
 edge=(c==2||c==4||c==5)?1.:-1.;
 float t=motion.w, q=placement.w;
 float pulse=pow(max(0.,cos(6.2831853*(u-t*.19-v*.24))),140.);
 float width=mix(2.7,1.05,q)+pulse*1.1;
 pos.xy+=edge*width*vec2(-d.y,d.x);
 vec3 ink=mix(vec3(.095,.21,1.),vec3(.28,1.,.81),v);
 float depth=smoothstep(-225.,200.,pos.z);
 float power=gl_InstanceID==0?1.:q*.52;
 light=vec4(mix(ink,vec3(.92,1.,1.),pulse*.83),power*(.35+depth*1.25+pulse));
 gl_Position=vec4(pos.xy/vec2(640.,-360.)+vec2(-1.,1.),0.,1.);
}"""
FRAG="""#version 330
in vec4 light;in float edge;out vec4 color;
void main(){color=vec4(light.rgb,light.a*(1.-smoothstep(.06,1.,abs(edge))));}"""
QUAD="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID&1,gl_VertexID>>1);gl_Position=vec4(uv*vec2(2.,-2.)+vec2(-1.,1.),0.,1.);}"""
BLIT="""#version 330
uniform sampler2D image;in vec2 uv;out vec4 color;
void main(){color=texture(image,uv);}"""

def play(start,full,fps,hints,test=False,backend="auto",kind="builtin:signal"):
    if not 1<=start<=6 or fps not in (30,60):raise ValueError("Invalid settings")
    if kind=="builtin:signal":
        scene=Signal(start,hints)
    elif kind in ("builtin:gridline","builtin:drift"):
        from studies import Study
        scene=Study(start,hints,kind)
    else:
        raise ValueError("Unknown built-in presentation")
    clock=pg.time.Clock()
    last={}
    def frame(renderer):
        if fps==30:clock.tick(30)
        gl=hasattr(renderer,'ctx')
        last.update(engine="GL" if gl else "CPU",fallback=not gl and backend=="auto")
        if test:
            if scene.index==5:pg.event.post(pg.event.Event(pg.QUIT))
            else:scene.go(scene.index+1)
    run(scene,title=kind.split(":")[1].title()+"  /  Lume Player",backend=backend,fullscreen=bool(full),after_draw=frame,fixed_dt=1.1 if test else None)
    print(json.dumps(last))
