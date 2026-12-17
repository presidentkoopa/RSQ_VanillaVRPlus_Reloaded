# Vanilla+ 0.11

RS VR Weapons' Vanilla and Vanilla+ sets, rebuilt for **QuestZDoom 17.3**. Stock engine, no engine changes, no ACS.

**It stands alone.** Load it on Doom II (or Doom, or Freedoom) with your own maps and monster mods. The RSQ UBQ Series
mods are optional; the ones it knows find it by name.

```
doom2.wad  ->  your maps and monster mods  ->  VanillaPlus_0.11.pk3  ->  HUDs, effects, RSQ series pk3s
```

- **Load only one weapon mod.** Not with Brutal Doom, WoS Reloaded or GNRC Reloaded.
- **Pick a set on New Game** (the player class):
  - **Vanilla**: Doom's nine weapons, exactly (the pistol drawn as RS VR Weapons' black pistol). Doom's damage, timing,
    sounds, ammo and pickups; no reloading. Every shot lands on the same tic as Doom's own gun (checked on the rig against
    Doom's classes). Options > Vanilla+ > Unlock Fire Rates: every new trigger pull fires at once.
  - **Vanilla+**: RS VR Weapons' Vanilla+ set: 18 guns, nearly all reloaded by hand in VR, a second fire mode on every
    gun, every pull fires as fast as you pull.
- **Doom's pickups hand out the set you play.** A shotgun on the floor is Doom's shotgun for Vanilla; for Vanilla+ it
  is the next gun on that pickup's list you do not have yet (the floor shows which).

## Gun Look: cube guns (0.9)

<p align="center"><img src="renders/gun_look_cube_guns.png" alt="Every Vanilla+ gun in the cube look, side and three-quarter" width="900"></p>

**Gun Look**, at the top of Options > Vanilla+, switches every gun between cubes and its own model. **Cube is the default.**
Each gun's own model is sampled into cubes of about 2 mm, every cube in the nearest of Doom's own colors for that gun (its
Doom II sprite: pistol, shotgun, super shotgun, chaingun, rocket launcher, plasma rifle, BFG, chainsaw; Doom's palette
for the rest). Every moving part stays its own part, and each part sits within one cube of where the model has it, so
every reload, slide, pump and drum works the same in both looks. The gun in your hand, its off-hand copy, the parts
in your off hand, dropped magazines and the 3D pickups all change together.

- `tools/cubetwin.py` makes the cube twins and their model definitions from the pk3 (`tools/gunlook/config.json`; Doom's
  art is read from your doom2.wad, never kept here); `tools/gunlook/patch_pk3.py` adds the option. 98 models, 2.1
  million faces in all.

## The Vanilla+ guns

From RS VR Weapons (its Weapon Sheets, gun classes and Model Cards). "Reload by hand" is what your off hand does in VR.

| Slot | Gun | Fire | Second button | Holds | Reload by hand |
|---|---|---|---|---|---|
| 1 | Longbar Chainsaw | cuts | rev burst: a second at double damage, then a rest | - | - |
| 2 | Black Handgun (the Blue Handgun in your off hand) | one per pull | double tap | 15 | magazine, then the slide when it ran dry |
| 3 | Shotgun | 7 pellets, Doom's spread | slug | 8 | shells one at a time into the side port; pump after each shot (spent shells fly out of it) |
| 3 | Super Shotgun | both barrels | one barrel | 2 | barrels fall open, a shell in each, flick it shut |
| 3 | Quad Super | 20 pellets | slug | 4 | shells one at a time up behind the grip; pump after each shot |
| 4 | Cola Revolver | .357, one per pull | fan the hammer | 12 | cylinder swings out, all twelve in at once, flick it shut |
| 5 | M16 | single | picks single / three-round burst / auto | 20 | magazine, then the charging handle when it ran dry |
| 6 | Tec9 | automatic | shred: twice the rate | 32 | magazine, then the bolt when it ran dry |
| 7 | Chaingun | automatic, barrels spin up | keep the barrels spinning | 100 | ammo box under the receiver |
| 7 | Machine Gun | automatic | underbarrel grenade (your grenades, else a rocket) | 50 | its magazine; the underbarrel: steady the gun, off trigger, push the tube open, a round in, pull it shut |
| 8 | RPG | rockets | homing rocket | 6 | the drum (it turns a chamber a shot), in from the right side |
| 9 | Plasma Rifle (the Blue Plasma Rifle in your off hand) | plasma | overcharge: five at once | 50 | cell |
| 9 | Railgun | rail, 10 cells, through BD22 VR's live scope | the scope: 1x with a red dot, or 3x | 50 | magazine |
| 9 | Bolter | bolt | three-bolt burst | 10 | magazine |
| 0 | BFG 10000, BFG Rifle | the BFG, 40 cells | Doom's beta BFG stream | your cells | - |
| 0 | Flame Cannon | a stream of fire, fire where it lands | five-shot napalm spread | 100 | canister |
| 0 | Unmaker | a laser bolt every tic | three bolts | 100 | the skull, in from the top |

## Reloading, dual wield, grenades

- **In VR, every Vanilla+ gun reloads by hand** (BD22 VR's real reload, each gun's numbers from RS VR Weapons' own
  Model Cards). Press reload: the magazine drops out (or the gun opens). Take a new one with the off-hand trigger
  away from the gun (or the off grip, 50 cm or more from it), bring it to the gun and push it home. A gun that ran dry
  then wants its slide / charging handle / bolt pulled back with the off hand. Pump guns: shells one at a time into
  the port, and work the pump with the off hand after each shot (or pull the trigger and the gun pumps itself).
  Break-open guns: put the shells in from behind and flick the gun shut. Slides, handles and bolts run back on every shot and
  lock back when the gun runs dry; with the magazine out, a round still in the chamber fires. Options > Vanilla+ has BD22 VR's reload rows
  (Reloading: VR / Stock, where new magazines come from, what grabs them).
- **Not in VR, Reloading = Stock, or the gun in your off hand:** the gun's own timed reload, on the reload button or
  **pointing the gun down and pulling its trigger** (the Reload Gesture, BD22 VR's).
- **Dual wield** as in BD22 VR: owning a gun is owning both hands' versions; the **Dual Wield** key (Controls) puts
  the held gun's other version in your off hand, or empties it. Per-gun on/off under Options > Vanilla+ > Dual Wield.
- **A frag grenade** in your off hand (the weapon sets' grenade: pin with your other hand or your teeth, throw by
  swinging), and the Quick Grenade key. With RSQ Grenade loaded, it stands down for RSQ Grenade's.

## Options

Options > Vanilla+: Gun Look, VR Hands, Hand Skin Tone, HUD Ammo; Reload Gesture; True Bullets, Ballistics, VR Punching, Butt
Strike, Instant Switch, Rocket Lock-On; Two-Hand Shotguns, Two-Hand Grip; the grenade's rows; Casing Models; Dual
Wield; Test and Debug. The layout is BD22 VR Reloaded's.

## With the RSQ series

Built on BD22 VR's systems (the same off hand, dual wield and services the series looks for), so the series mods
find it as they find BD22 VR. Known by name in: **Wheel** (magazine guns), **Score** (gun classes, SSG / BFG roles),
**Visual Rewards** (hit colours), **Distance Grab** (Vanilla+'s weapon pickups pull as weapons), **Gun Cards** (the
rifles' fire mode). Checked loaded with every series mod at once on the rig: no errors.

## Progress

- **0.11 (2026-12-17):** Quick Kick for Vanilla+: the zoom button kicks any time, whatever your hands are doing (a
  menu row turns it off; Vanilla stays Doom, with no kick). The Vanilla class starts with its own fist and pistol, so a
  pistol pickup no longer gives a second pistol. Fixes from the 2026-12-12 code read now in the pk3: gun timers carried
  from the map before, the off-hand reload taking the main gun's magazine, flames burning their shooter, the pickups'
  per-tic lookups. The M203's spent case makes a sound when it lands.
- **0.10 (2026-12-17):** the cube Pistol, Shotgun, Super Shotgun and grenade animate.
- **0.9 (2026-12-17):** Gun Look, cube guns for every gun, Cube by default; every options row has its tooltip, none with
  parentheses.
- **0.8:** the series' Dual button; every options page with the tooltip panel.
- **Next:** hands on the guns (BD22 VR's hands are fitted to BD22's meshes, not yet to these, so the gun hand is not
  drawn on Vanilla+'s guns); where each magazine, shell and part sits in your off hand may need moving once seen in a
  headset; the railgun's scope picture may come out turned.

## Credits

- Guns, meshes and their numbers: **RS VR Weapons** (presidentkoopa), its Vanilla and Vanilla+ sets and their sources.
- Hands and poses: **Ermac**, Rusted Legacy / Force Unleashed (MIT, models/rsq/LICENSE_RustedLegacy_MIT.txt).
- The chaingun's ammo box: **Ermac**'s Force Unleashed ammo box, as RS VR Weapons uses it (AMMO_MODELS.md).
- Fire, smoke and the Unmaker's glow: **RS Ballistics**' own flipbook generator (tools/gen_flipbooks.py), rendered as
  sprites (tools/fxsprites.py); flamer and shell casing sounds from RS Ballistics.
- VR systems: **BD22 VR Reloaded** (presidentkoopa), through **WoS Reloaded**'s standalone build.
- Sounds: RS VR Weapons, RS Combat FX, RS Ballistics, Doom II.
- Doom's weapons: id Software, via QuestZDoom 17.3 (Emawind84).
