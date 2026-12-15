from lib import *; from engine import *; from figure import figure
import math
poses=[lambda t:dict(sh_n=0,el_n=-8,sh_f=0,el_f=-8),
 lambda t:dict(step=0.0,sh_n=-18,el_n=-15,sh_f=18,el_f=-10,bob=-3),
 lambda t:dict(step=0.25,sh_n=0,el_n=-12,sh_f=0,el_f=-10),
 lambda t:dict(sh_n=-28,el_n=-95,sh_f=-24,el_f=-95),
 lambda t:dict(sit=True,sh_n=-12,el_n=-20,sh_f=-8,el_f=-20),
 lambda t:dict(sit=True,sh_n=-55,el_n=-25,sh_f=-15,el_f=-30)]
cv=Image.new('RGBA',(1500,560),(21,76,73,255))
cam=lambda t:(W/2,H/2,1)
for i,p in enumerate(poses):
    f=figure(p,(130+i*250,520),scale=1.0)
    M=mT(0,0)
    draw_node(cv,f,np.eye(3),0)
cv.convert('RGB').save('test_fig.png')
