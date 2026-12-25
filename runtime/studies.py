"""Two trusted, offline studies. All quantities are illustrative."""
import math
import pygame as pg
from signal_show import Signal, face, QUAD, BLIT, W, H

INK='#182d28'
GREEN='#087952'
MUTE='#536c63'
PAPER='#f2f5ee'
NIGHT='#142539'
SAND='#ffdb99'
CORAL='#ff785d'
FOAM='#fff4da'

class Study(Signal):
    def __init__(self, start, hints, kind):
        self.grid = kind == "builtin:gridline"
        self.base = PAPER if self.grid else NIGHT
        super().__init__(start,hints)
        self.background=self.base
        self.pointer=self.click
        self.reset_model()

    def reset_model(self):
        self.capacity=self.target=5
        self.route=0
        self.travel=0
        self.wind=0
        self.fade=1

    def reset(self):
        if not self.blank:
            self.reset_model()
            self.go(0)

    def black(self):
        super().black()
        if not self.blank:self.background=self.base

    def go(self,i):
        old=self.index
        super().go(i)
        if old!=self.index:
            self.fade=0
            self.travel=0
            if self.index==0:self.reset_model()

    def turn(self,a):
        if self.blank:return
        if self.grid:
            self.target=max(1,min(10,self.target+(1 if a>0 else -1)))
        else:
            self.route=1 if a>0 else -1
            self.go(3)
            self.travel=0

    def click(self,e,pos):
        if self.blank or not pos:return
        x,y=pos
        press=e.type==pg.MOUSEBUTTONDOWN and e.button==1
        if self.grid:
            if (press or (e.type==pg.MOUSEMOTION and e.buttons[0])) and 80<=x<=446 and 449<=y<=517:
                self.target=max(1,min(10,round(1+9*(x-96)/330)))
        elif press and 76<=x<=492 and 431<=y<=515:
            self.turn(-1 if x<283 else 1)

    def update(self,dt):
        if self.blank:return
        self.clock+=dt
        self.fade=min(1,self.fade+dt*3)
        self.capacity+=(self.target-self.capacity)*(1-math.exp(-10*dt))
        self.wind+=(self.route-self.wind)*(1-math.exp(-7*dt))
        if self.index>=3:self.travel=min(1,self.travel+dt/4)

    def text(self,s,x,y,n,c):
        self.canvas.blit(face(n).render(str(s),True,c),(x,y))

    def software(self,screen,node):
        self.canvas=screen
        screen.fill(self.base)
        if self.grid:self.energy()
        else:self.ocean()

    def opengl(self,ctx):
        # The same portable drawing code, composited as a single RGBA layer.
        import moderngl as gl
        program=ctx.program(vertex_shader=QUAD,fragment_shader=BLIT)
        vao=ctx.vertex_array(program,[])
        tex=ctx.texture((W,H),4)
        surface=pg.Surface((W,H))
        def render(node,size):
            self.software(surface,node)
            tex.write(pg.image.tobytes(surface,'RGBA'))
            tex.use(0)
            vao.render(gl.TRIANGLE_STRIP,vertices=4)
        return render

    def samples(self):
        for h in range(24):
            load=1.3+2*math.exp(-((h-7)/2)**2)+3*math.exp(-((h-19)/2.6)**2)
            sun=max(0,math.sin((h-6)*math.pi/12))*self.capacity
            yield load,sun

    def energy(self):
        t=self.text
        s=self.canvas
        i=self.index
        data=list(self.samples())
        total=sum(a for a,b in data)
        used=sum(min(a,b) for a,b in data)
        for j in range(3):
            pg.draw.rect(s,GREEN,(76+j*11,60-7*j,7,15+j*7),border_radius=3)
        t('Gridline',121,42,30,INK)
        t('ENERGY LAB     /     MODEL DAY                                 0%d    /    06'%(i+1),774,52,15,MUTE)
        title=['Solar, sized.','A day of use.','Follow the sun.','Find the fit.','After sunset.','The right size.'][i]
        t(title,72,164+int(15*(1-self.fade)),52,INK)
        t(['Model a home solar array.','Demand peaks in the evening.','Generation peaks at noon.','Drag to change peak output.','No battery. The grid fills gaps.','More power can mean surplus.'][i],76,247,22,MUTE)
        pg.draw.rect(s,'#dfeadc',(72,334,380,217),border_radius=24)
        t('Peak solar output',96,358,20,INK)
        t(f'{self.target} kW',94,390,44,GREEN)
        pg.draw.line(s,'#adbfaf',(96,482),(426,482),6)
        x=96+round(330*(self.capacity-1)/9)
        pg.draw.line(s,GREEN,(96,482),(x,482),6)
        pg.draw.circle(s,GREEN,(x,482),13)
        pg.draw.circle(s,'white',(x,482),6)
        t('1 kW',94,503,15,MUTE)
        t('10 kW',377,503,15,MUTE)
        pg.draw.rect(s,'white',(496,139,712,462),border_radius=26)
        t('Demand met by solar',534,169,21,MUTE)
        t(f'{used/total:.0%}',530,200,57,INK)
        t('Grid import',828,178,17,MUTE)
        t('Surplus',1016,178,17,MUTE)
        t(f'{total-used:.1f} kWh',828,211,24,INK)
        t(f'{sum(b for a,b in data)-used:.1f} kWh',1016,211,24,INK)
        for n in (0,5,10):
            y=498-n*20
            pg.draw.line(s,'#e4eae6',(574,y),(1171,y))
            t(n,535,y-10,16,MUTE)
        # Focus on demand, generation and evening import as the story advances.
        if i in (1,2,4,5):
            hour={1:7,2:12,4:19,5:13}[i]
            a,b=data[hour]
            x=584+25*hour
            pg.draw.rect(s,'#eaf5e6',(x-12,298,25,200),border_radius=6)
            label={1:('Demand',a),2:('Solar',b),4:('Grid',max(0,a-b)),5:('Surplus',max(0,b-a))}[i]
            t(f'{hour:02}:00   /   {label[0]}   {label[1]:.1f} kW',min(x-60,983),267,16,GREEN)
        pts=[]
        for h,(a,b) in enumerate(data):
            x=584+25*h
            ht=round(20*b)
            if ht:pg.draw.rect(s,'#a7e588' if i!=1 else '#dceada',(x-9,498-ht,18,ht),border_radius=5)
            pts.append((x,498-round(20*a)))
            if h%6==0:t('%02d:00'%h,x-12,509,16,MUTE)
        pg.draw.lines(s,GREEN,False,pts,4)
        pg.draw.circle(s,GREEN,pts[7 if i==1 else 19],7)
        for x,c,label in [(577,GREEN,'Demand · kW'),(793,'#a7e588','Solar · kW')]:
            pg.draw.circle(s,c,(x,566),7)
            t(label,x+16,554,17,MUTE)
        t('Illustrative hourly model   /   No storage',76,643,17,MUTE)
        if self.hints:t('A  /  D    Adjust output       →    Next',891,641,18,INK)

    def point(self,f):
        # Constant northward drift and a sinusoidal cross-current, in chart units.
        return (int(609+488*f),int(429-60*f+70*math.sin(math.pi*f)+68*f*self.wind))

    def ocean(self):
        t=self.text
        s=self.canvas
        i=self.index
        for ring in range(19):
            pts=[]
            for k in range(161):
                a=k*math.tau/160
                r=68+ring*12+13*math.cos(3*a)+7*math.sin(5*a+self.clock*.22)
                pts.append((1080+r*math.cos(a),294+r*.76*math.sin(a)))
            pg.draw.aalines(s,'#29485a',True,pts)
        for x in range(570,1250,45):
            for y in range(105,620,40):
                a=.5*math.cos(x*.006+y*.004+self.clock*.36)
                pg.draw.aaline(s,'#4a7181',(x,y),(x+12*a,y-9))
        pg.draw.circle(s,SAND,(1097,301),32)
        pg.draw.circle(s,NIGHT,(1097,301),8)
        t('BEACON',1057,233,16,FOAM)
        pg.draw.line(s,'#849aa4',(609,429),(1097,429),1)
        p=self.travel if i==3 else 1
        for k in range(101):
            pos=self.point(k/100)
            if k/100<=p:pg.draw.circle(s,CORAL,pos,3)
            elif k%4==0:pg.draw.circle(s,FOAM,pos,2)
        pg.draw.circle(s,FOAM,(609,429),7)
        t('DEPARTURE',573,452,15,FOAM)
        x,y=self.point(p)
        pg.draw.polygon(s,FOAM,[(x+16,y),(x-12,y-11),(x-6,y),(x-12,y+11)])
        t('FIELD NOTES    /    03',78,56,17,SAND)
        t('DRIFT      +      0%d   /   06'%(i+1),1022,56,17,FOAM)
        hit=self.route==-1
        title=['Drift','The current','Set course','Under way','Landfall' if hit else 'Off course','Try again'][i]
        t(title,71,159+int(16*(1-self.fade)),73 if i else 108,FOAM)
        lines=[('A crossing in moving water.','Can you reach the beacon?'),('The water carries you north.','The grey line points due east.'),('Choose a heading.','The current stays the same.'),('Watch the coral track.','Change course to replay.'),('Inside the beacon radius.' if hit else 'You missed the beacon.','Try another heading below.'),('R resets your journey.','A or D takes a different route.')][i]
        for j,line in enumerate(lines):t(line,77,319+j*34,23,FOAM)
        for j,label in enumerate(['A    North-east','D    South-east']):
            active=self.route==2*j-1
            pg.draw.rect(s,CORAL if active else '#284358',(77+212*j,441,198,62),border_radius=8)
            t(label,94+212*j,458,21,NIGHT if active else FOAM)
        t('Heading   /   '+['East','South-east','North-east'][self.route],78,535,18,SAND)
        t('Illustrative currents    ·    Not for navigation',78,645,16,FOAM)
        if self.hints:t('A  /  D    Choose       →    Next',933,641,18,FOAM)
