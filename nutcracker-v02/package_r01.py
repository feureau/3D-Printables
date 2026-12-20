from build_r01 import *
from donut_orca import package
for label,group,layout in [('tools',names[:5],[('Body and pockets',(0,0),names[:2]),('Finish and hat',(1,0),names[2:4]),('Jacket',(0,-1),names[4:5])]),('handles',names[5:],[('Handles',(0,0),names[5:])])]:
    package(out/f'nutcracker_r01_{label}.3mf',group,layout,[(55,55),(185,185)])

