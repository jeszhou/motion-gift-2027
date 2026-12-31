# 仅用于起步。以秒为单位。原片中段已接到接力台阶，并保留开头、结尾的对位。
from toys import *
length=28.20
joins=[(6.5,.224,.227,0,.50,.5),(11.5,.471,.349,1,.50,.49),
       (15.77,.344,.356,2,.518,.495),(23.87,.297,.349,0,.50,.50)]
def scene(e,t):
 e.reset(t)
 if t<6.50:pry(e,t)
 elif t<11.50:console(e,t-6.50)
 elif t<15.77:fork(e,t-11.50)
 elif t<23.87:cross_steps(e,t-15.77)
 else:reply(e,t-23.87)
 if 5.86<t<6.5:anchor(e,2.31,ramp(t,5.86,.64),1.645,.044)
 if 6.5<=t<7.24:anchor(e,1.85,1-ramp(t,6.5,.74),1.645,.044)
 if 10.49<t<11.50:
  approach(e,ramp(t,10.49,.914),v(0,-.372,1.071),2.847,RY(.031)@RZ(.04))
 if 11.5<=t<11.96:
  # Keep first sphere continuous with the question mark.
  if t<11.786:e.objs[2]=[a for a in e.objs[2] if abs(a[12]-.505)>.002]
 if 15.17<t<15.77:
  approach(e,ramp(t,15.17,.624),v(2.11,-3.18,.393),3.905,RZ(-.157))
 if 23.029<t<23.87:anchor(e,1.254,ramp(t,23.029,.841),2.122)
 if 23.87<=t<24.773:anchor(e,2.31,1-ramp(t,23.87,.903),2.122)
 if abs(t-11.5)<.64 or abs(t-15.77)<.64:e.flash=0
