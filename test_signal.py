import sys
sys.path.insert(0,"runtime")
import pygame as pg
from signal_show import Signal
s=Signal()
s.go(3)
s.update(.5)
before=s.state
s.go(1)
assert before==s.origin
s.go(4)
s.drag(pg.event.Event(pg.MOUSEMOTION,rel=(42,72),buttons=(1,0,0)),(50,50))
s.update(.1)
assert s.spin>0 and s.pitch>0
s.black()
t=s.clock
s.update(1)
assert s.clock==t and not s.layer.alpha
s.black()
s.reset()
assert s.index==0 and s.goal==s.goal_y==0
print("Signal interaction OK")
