#!/usr/bin/env python3
"""patch_0_11.py: Vanilla+ 0.11 from the 0.10 tree (the set's full build needs the RS VR Weapons checkout, which is gone;
its pk3 is patched in place, as 0.9 and 0.10 were). Idempotent.
    python3 tools/patch_0_11.py <tree>
- the source's own zscript (src/zscript/rsvp) goes in: its 2026-12-12 code-read fixes had never reached the pk3 (timers
  from the map before, the off hand's reload taking the main gun's magazine token, flames burning their shooter, the
  pickups' per-tic lookups), the Vanilla class's start (its own Fist and Pistol: no second pistol in slot 2), the kick;
- THE QUICK KICK (kick.zs): Vanilla+ only, the zoom button; its sounds (RS CombatFX melee), rsvp_kick, a menu row with
  its tooltip, the tooltip panel rebuilt (the series' tools/rsmenu/rstips.py);
- the M203's spent case bounced with "GrenadeLauncher/Casing", a sound defined nowhere: it uses weapons/shell."""
import os, sys, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
T = sys.argv[1]
RSFX = os.environ.get('RSFX', '/home/claude/rs_combatfx')
HUB = os.environ.get('RSQ_UBQ', '/home/claude/rsq_ubqseries')


def rw(name, fn):
    p = os.path.join(T, name); s = open(p, errors='replace').read(); n = fn(s)
    if n != s: open(p, 'w').write(n)


# 1. the source's zscript
for f in sorted(os.listdir(os.path.join(REPO, 'src', 'zscript', 'rsvp'))):
    shutil.copyfile(os.path.join(REPO, 'src', 'zscript', 'rsvp', f), os.path.join(T, 'zscript', 'rsvp', f))
rw('ZSCRIPT.zs', lambda s: s if 'rsvp/kick.zs' in s else s.replace('#include "zscript/rsvp/players.zs"\n', '#include "zscript/rsvp/players.zs"\n#include "zscript/rsvp/kick.zs"\n'))

# 2. the kick's sounds, setting, menu row
d = os.path.join(T, 'sounds', 'rsvp', 'kick'); os.makedirs(d, exist_ok=True)
for src, dst in (('melee/unsorted/SWING1.ogg', 'swing.ogg'), ('melee/unsorted/PUNCH.ogg', 'hit.ogg'), ('melee/unsorted/FISTSTR2.ogg', 'wall.ogg')):
    shutil.copyfile(os.path.join(RSFX, 'sounds', src), os.path.join(d, dst))
SND = ('\n// THE QUICK KICK (zscript/rsvp/kick.zs): RS CombatFX melee\n'
       'rsvp/kickswing  sounds/rsvp/kick/swing.ogg\n'
       'rsvp/kickhit    sounds/rsvp/kick/hit.ogg\n'
       'rsvp/kickwall   sounds/rsvp/kick/wall.ogg\n')
rw('SNDINFO.rsvp', lambda s: s if 'rsvp/kickswing' in s else s.rstrip('\n') + '\n' + SND)
open(os.path.join(T, 'CVARINFO.rsvpkick'), 'w').write('// Quick Kick (zscript/rsvp/kick.zs): Vanilla+ only, the zoom button\nuser bool rsvp_kick = true;\n')
ROW = ('\t// tip: The zoom button kicks, any time, whatever your hands are doing. Vanilla+ only.\n'
       '\tOption "Quick Kick", "rsvp_kick", "OnOff"\n')
def menu(s):
    if '"rsvp_kick"' in s: return s
    a = '\tSubmenu "Vanilla+ Gun Swaps", "RSVP_SwapOptions"\n'
    assert a in s, 'MENUDEF.rsvp: no Gun Swaps row'
    return s.replace(a, a + ROW, 1)
rw('MENUDEF.rsvp', menu)

# 3. the M203 case's bounce
rw('zscript/rsr/rsr_m203.zs', lambda s: s.replace('BounceSound "GrenadeLauncher/Casing";', 'BounceSound "weapons/shell";	// 0.11: was "GrenadeLauncher/Casing", defined nowhere'))

# 4. the tooltip panel from the menu's "// tip:" lines
sys.path.insert(0, os.path.join(HUB, 'tools', 'rsmenu'))
import menutool, rstips
untipped = rstips.build(T, menutool, 'VanillaPlus')[4]
if untipped: raise SystemExit('tooltips: rows without a "// tip:" line: %s' % ', '.join(untipped))
rstips.run(T, menutool, look='VanillaPlus')
print('0.11 patched:', T)
