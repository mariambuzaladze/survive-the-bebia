import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from parts import *
reset(); m = Mesh('radio')
m.box((0, .11, 0), (.34, .2, .1), 'worktop', step=.1); m.box((0, .11, .051), (.32, .18, .004), 'enamel_white', step=.1, tint=.8)
m.box((-.065, .11, .0545), (.17, .15, .004), 'radio_cloth', step=.1); m.box((.095, .15, .0545), (.11, .05, .004), 'lace_solid', step=.1)
for x in (.065, .125): m.tube([(x, .075, .05), (x, .075, .072)], [.018, .016], 'iron', 12)
m.tube([(-.14, .21, 0), (-.1, .26, 0), (.1, .26, 0), (.14, .21, 0)], [.007]*4, 'iron', 6); m.tube([(.15, .2, -.03), (.3, .55, -.06)], [.003, .002], 'zinc', 5)
m.build(ground=False, dist=.3); export('assets/models/props/radio.glb')
