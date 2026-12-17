#!/usr/bin/env python3
"""patch_pk3.py: puts GUN LOOK into an unpacked Vanilla+ pk3 after tools/cubetwin.py has made the twins (the set's full
build needs the RS VR Weapons checkout, which is gone; this set's pk3 is patched in place, as its last releases were).
    python3 tools/gunlook/patch_pk3.py <tree>
Adds: the Gun Look option (rsvp_look, Cube by default) at the top of the options page with its tooltip, the handler, the
include; rewrites the two tips that had parentheses (series tooltip rule: American, short, no parentheses)."""
import os, sys, re
T = sys.argv[1]
def rw(name, fn):
    p = os.path.join(T, name); s = open(p, errors='replace').read(); n = fn(s)
    if n != s: open(p, 'w').write(n)

open(os.path.join(T, 'CVARINFO.rsvpcube'), 'w').write('// Gun Look (owner 2026-12-16/17): 1 the cube guns, 0 the guns\' own models. tools/cubetwin.py\nuser int rsvp_look = 1;\n')

ROW = ('\t// tip: Shows your guns as cubes in Doom\'s own colors, or as their own models.\n'
       '\tOption "Gun Look", "rsvp_look", "RSVPC_Look"\n')
def menu(s):
    if '"rsvp_look"' not in s:
        s = s.replace('\t// tip: Shows your VR hands on the controllers.\n\tOption "VR Hands", "rsq_hands", "OnOff"\n',
                      ROW + '\t// tip: Shows your VR hands on the controllers.\n\tOption "VR Hands", "rsq_hands", "OnOff"\n', 1)
        s = 'OptionValue "RSVPC_Look"\n{\n\t1, "Cube"\n\t0, "Original"\n}\n\n' + s
    s = s.replace('(the same switch as in VR Options).', 'It is the same switch as in VR Options.')
    s = s.replace('(35 is one second).', '35 is one second.')
    return s
rw('MENUDEF.rsvp', menu)
assert '"rsvp_look"' in open(os.path.join(T, 'MENUDEF.rsvp')).read(), 'menu row not placed'

def tips(s):
    if 'RSTIP_RSQ_Options_GunLook' not in s:
        s = s.replace('RSTIP_RSQ_Options_VRHands = ',
                      'RSTIP_RSQ_Options_GunLook = "Shows your guns as cubes in Doom\'s own colors, or as their own models.";\n'
                      'RSTIP_RSQ_Options_GunLook_D = "Cube";\nRSTIP_RSQ_Options_GunLook_V = "1";\nRSTIP_RSQ_Options_VRHands = ', 1)
    s = s.replace('(the same switch as in VR Options).', 'It is the same switch as in VR Options.')
    s = s.replace('(35 is one second).', '35 is one second.')
    return s
rw('language.rstips', tips)

rw('MAPINFO.rsvp', lambda s: s if 'RSVPC_GunLook' in s else s.replace('"RSQ_Switch"', '"RSQ_Switch", "RSVPC_GunLook"', 1))
rw('ZSCRIPT.zs', lambda s: s if 'rsvpc/gunlook.zs' in s else s.rstrip('\n') + '\n#include "zscript/rsvpc/gunlook.zs"\n')
for f, k in (('MAPINFO.rsvp', 'RSVPC_GunLook'), ('ZSCRIPT.zs', 'gunlook.zs')):
    assert k in open(os.path.join(T, f)).read(), f
print('patched', T)
