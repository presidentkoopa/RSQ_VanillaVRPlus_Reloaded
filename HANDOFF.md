# Vanilla+ (QZD): where it stands (2026-12-17)

## UNDONE (next session, 2026-12-17 05:00; owner's order: GNRC, WoS, then the rest)
- 0.11 delivered, not loaded in the engine (the owner loads it): tools/patch_0_11.py on the 0.10 tree (/tmp/agB/vp):
  src/zscript/rsvp into the pk3 (the 2026-12-12 code-read fixes had never reached it), the Vanilla class starts with
  RSVP_Fist / RSVP_Pistol (no second pistol), Quick Kick (kick.zs, Vanilla+ only, the zoom button, rsvp_kick with a menu
  row), the M203 case's bounce sound. Packed with models LZMA (62 MB; 0.10 was 93 plain zip).
- Open: the owner's headset pass (Gun Look, the kick); hands on the guns; credits before release.
- Engine launches need the owner's word each time (owner 2026-12-17: "code fixes only"; auto mode blocked a launch). Ask
  for one batched load check, then build the pk3 and deliver to C:\Users\Command\Desktop\WEAPONTEST.

## 0.10 (2026-12-17): the Lego Pistol, Shotgun, Super Shotgun and grenade animate
- Their models move by frames; tools/cubetwin.py now writes every frame for an animated model, each part following its
  own move from the frame where it is largest (an affine fit, since parts hide by shrinking to a point; misfit <= 0.16
  units; every part's box within 1.5 cubes in every frame). Animated twins capped at 1,500,000 vertex records (the
  grenade went to 2.5 mm cubes). All twins greedy-meshed (saved 1%: the size is the 2 mm detail). pk3 93 MB (0.9: 81).
- Rig: one load, reached MAP01, no script error (/tmp/vp010_load.log). Rebuild: tree /tmp/agB/vp, cubetwin.py, zip -r -X.

## 0.9: Gun Look (owner 2026-12-16/17: the cube look as a menu option in every set, Cube by default, maximum detail)
- pk3/VanillaPlus_0.9.pk3 = 0.8 patched in place (the full build needs the RS VR Weapons checkout, which is gone: the
  owner deleted that repo as bad, so its cards are not to be trusted; nothing new here reads them).
- tools/cubetwin.py (config tools/gunlook/config.json): every model under models/rsvp/ gets a cube twin under
  models/rsvp_cube/ in its own coordinates and surface order (one grid per surface, so overlapping parts stay whole),
  about 2 mm cubes (each folder's cm per model unit from Bloom's measured copies of the same models, else 1), colours
  snapped to Doom's own art for the gun, read from the IWAD (WS_IWAD): the Doom II sprite for pistol (PISGA0), shotgun,
  SSG, chaingun, rocket launcher, plasma, BFG, chainsaw and their Plus versions; PLAYPAL for the rest. 98 models, 2.1
  million faces. Every class drawing one (60: guns, off-hand copies, RSQ_Hands, RSR/RSB/RSP parts, RSVP_FloorGun,
  the launcher grenade) has a twin class (RSVPC_<class>, MODELDEF.rsvpcube, 277 blocks; clear-skin surfaces stay hidden).
  zscript/rsvpc/gunlook.zs RSVPC_GunLook switches each with A_ChangeModel: a player's items by that player's rsvp_look,
  world things (pickups, dropped mags) by the first player's.
- Reload numbers: unchanged, because every twin part's box is within 1.02 cubes of the original's (GUNLOOK.txt in the
  pk3, measured on the vertices the triangles use; the Bolter body carries 283 unused vertices from its part cuts).
- tools/gunlook/patch_pk3.py: CVARINFO.rsvpcube (user int rsvp_look = 1), the Gun Look row first on the options page
  with its tooltip, the handler and include. Rebuild: unpack 0.8, cubetwin.py, patch_pk3.py, zip -r -X.
- Choices made (owner 2026-12-17: decide look and menu, note it): the twins keep the models' own shapes and take Doom's
  colors (as Bloom's Colt), so the BD22 reload tables need no second set; Plus guns without a Doom sprite take Doom's
  palette; pickups and dropped parts follow the first player's setting.

## Menu audit (2026-12-17)
- Every row on every page (front, Gun Swaps, Dual Wield, Test and Debug) has its tooltip; the two that had parentheses
  are rewritten. Settings with no row (about 60) are internal switches of the borrowed systems (BD22 VR's rsr_ / rsq_
  internals, the WoS grenade generator's rsvpb_gn_ extras): left without rows on purpose.

## RSQ Wheel (owner 2026-12-17: every weapon of every set in the Wheel)
- The Vanilla class kept DoomPlayer's slots, which list Doom's classes, not this set's children of them: neither RSQ Wheel
  nor the number keys found any Vanilla gun but the start fist and pistol. RSVP_PlayerVanilla now lists them
  (src/zscript/rsvp/players.zs, also patched into the pk3), with Doom's Fist and Pistol beside them. It also had no name
  of its own (New Game showed DoomPlayer's "Marine"): Player.DisplayName "Vanilla".
- Rig, RSQ_Wheel.pk3, Every Weapon Its Own Card (wr_ring_layout 0), wr_debug 1, wr_toggle_main: class Vanilla+ with its
  18 guns given: 20 cards (18 + fist + the frag grenade); class Vanilla with its 8 guns given: 11 cards (8 + Doom's fist
  and pistol it starts with + the grenade). Gun Look swaps models only, never icons or sprites, so the Wheel's cards are
  the same in both looks. Logs /tmp/agB/runs/vp_wheel*.log.
- Open: the Vanilla class starts with Doom's own Pistol, and a pistol pickup gives RSVP_Pistol too: two pistols in slot 2.

## Rig (2026-12-17, one batched launch, /tmp/agB/runs/vp_gunlook.log)
- doom2.wad, class Vanilla+: loads with no script error; all 18 Plus guns given, drawn and fired in the cube look, each
  played its fire sounds; screenshots in both looks (M16, Shotgun) show the cube guns and the originals in place.

## Found (keep)
- The engine mirrors the off controller's frame: a part drawn there must be pre-mirrored to read right.
- A layer's move is (-L / xscale, U / zscale, -F / yscale) model units (rsq/hands.zs ModifyBobLayer3D).
- Firing out of a wait state aborts BD22 VR's reload (its WorldTick sees no tick for 2 tics): fire from inside the wait.
- BD22 VR's systems carry BD22-only corrections (the bore turn): check each against RS's untilted meshes.
- A pickup can be touched the tic it spawns, before PostBeginPlay: roll per-pickup choices lazily.
- User cvars cannot be read directly in play code: CVar.GetCVar(name, player).
- A pull inside a weapon's cycle is lost unless kept: track let-go / pulled again per tic (DoEffect).

## Next (in order)
1. The owner's pass on Gun Look in the headset; hands on the guns; LaserSight rows; sound pruning; credits before release.
2. The set has no kick (+zoom does nothing here); GrenadeLauncher/Casing (rsr_m203.zs) is defined nowhere.
