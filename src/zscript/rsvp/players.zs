// THE PLAYER CLASSES: New Game asks which set you play (MAPINFO.rsvp PlayerClasses).
//   Vanilla    Doom's start (fist, pistol, 50 bullets) and Doom's guns, exactly (vanilla.zs). weaponSet 0.
//   Vanilla+   RS_VR_Weapons' Vanilla+ set (plusguns.gen.zs: RSVP_PlayerPlus, its slots generated with the guns). weaponSet 1.

class RSVP_PlayerVanilla : DoomPlayer
{
	Default
	{
		// RSVP_PlayerVanilla slots (owner 2026-12-17: every weapon of every set in RSQ Wheel). This set's Vanilla guns are
		// Doom's classes' children, which DoomPlayer's slots do not list: neither RSQ Wheel nor the number keys found them.
		// Doom's own Fist and Pistol stay beside them (the class starts with Doom's). Vanilla+ (RSVP_PlayerPlus) sets its own.
		// Its name on New Game (it showed DoomPlayer's "Marine"; the README and the menu call it Vanilla).
		Player.DisplayName "Vanilla";
		// Doom's start, in this set's own classes (Doom's Fist and Pistol here and RSVP_Pistol from a pickup gave two
		// pistols in slot 2). The first StartItem clears DoomPlayer's list.
		Player.StartItem "RSVP_Pistol";
		Player.StartItem "RSVP_Fist";
		Player.StartItem "Clip", 50;
		Player.WeaponSlot 1, "RSVP_Fist", "RSVP_Chainsaw";
		Player.WeaponSlot 2, "RSVP_Pistol";
		Player.WeaponSlot 3, "RSVP_Shotgun", "RSVP_SuperShotgun";
		Player.WeaponSlot 4, "RSVP_Chaingun";
		Player.WeaponSlot 5, "RSVP_RocketLauncher";
		Player.WeaponSlot 6, "RSVP_PlasmaRifle";
		Player.WeaponSlot 7, "RSVP_BFG9000";
	}
	int weaponSet;		// 0 Vanilla, 1 Vanilla+ (RSVP_PairPickup.SetOf)
	property WeaponSet: weaponSet;
	bool quickUp[2];	// each hand's trigger has been let go since its last pull (Unlock Fire Rates)
	bool kickUp;		// the zoom button has been let go since the last kick (kick.zs)
	int kickAt;			// tics until the kick's blow lands (0: none on the way)
	int kickCool;		// tics until the next kick may start
	int quickLast[2];	// the tic of each hand's last quick shot

	// UNLOCK FIRE RATES (rsvp_vanilla_unlock): Vanilla's guns fire on every new pull, as fast as a hand can pull
	// (owner 2026-12-08: "i can fire IRL six times per second"), no faster than the gun's gap; both hands (dual wield).
	// Before the guns tick.
	override void PlayerThink()
	{
		QuickPull(0);
		QuickPull(1);
		QuickKick();
		Super.PlayerThink();
	}

	// THE QUICK KICK (kick.zs): Vanilla+ only, the zoom button, any time
	void QuickKick()
	{
		if (!player || player.mo != self || health <= 0)
			return;
		if (kickCool > 0) kickCool--;
		if (kickAt > 0 && --kickAt == 0)
		{
			bool air = !player.onground && vel.z != 0;
			class<Actor> blow = 'RSVP_KickBlow';
			if (FindInventory('PowerStrength', true)) blow = 'RSVP_KickBlowBerserk';
			let a = Spawn(blow, (pos.xy, pos.z + height * 0.4), ALLOW_REPLACE);
			if (a)
			{
				a.target = self;
				a.angle = angle;
				a.pitch = 0;
				a.vel = (AngleToVector(angle, (air ? 112 : 96) / double(RSVP_KickBlow.LIFE)), 0);
				a.CheckMissileSpawn(0);
			}
			A_RadiusThrust(5000, 64, RTF_NOIMPACTDAMAGE | RTF_NOTMISSILE);
		}
		bool down = (player.cmd.buttons & BT_ZOOM) != 0;
		if (!down) { kickUp = true; return; }
		if (!kickUp || weaponSet != 1 || kickCool > 0 || kickAt > 0)
			return;
		let cv = CVar.GetCVar('rsvp_kick', player);
		if (cv && !cv.GetBool())
			return;
		kickUp = false;
		kickAt = RSVP_KickState.WIND;
		kickCool = RSVP_KickState.COOL;
		A_StartSound("rsvp/kickswing", CHAN_AUTO);
	}

	static int QuickGap(Weapon w)
	{
		if (w is 'RSVP_Pistol')			return 4;
		if (w is 'RSVP_Shotgun')		return 6;
		if (w is 'RSVP_SuperShotgun')	return 8;
		if (w is 'RSVP_RocketLauncher')	return 6;
		if (w is 'RSVP_PlasmaRifle')	return 3;
		return 0;	// the fist, the saw, the chaingun, the BFG: Doom's
	}

	void QuickPull(int hand)
	{
		if (!player || player.mo != self)
			return;
		bool down = (player.cmd.buttons & (hand ? BT_OFFHANDATTACK : BT_ATTACK)) != 0;
		bool fresh = down && quickUp[hand];
		if (!down)
			quickUp[hand] = true;
		if (!fresh || !rsvp_vanilla_unlock)
			return;
		quickUp[hand] = false;
		let w = hand ? player.OffhandWeapon : player.ReadyWeapon;
		int gap = QuickGap(w);
		// 2026-12-12 code read: quickLast is a maptime stamp on the pawn, and the pawn travels; on the next map maptime
		// starts at 0, so the gap came out negative (always < gap) and every pull was refused until the new map had run
		// as long as the old one. A negative gap (a stamp from another map) now counts as long ago.
		int dt = level.maptime - quickLast[hand];
		if (gap <= 0 || (dt >= 0 && dt < gap) || (!hand && player.PendingWeapon != WP_NOCHANGE))
			return;
		let psp = player.FindPSprite(hand ? PSP_OFFHANDWEAPON : PSP_WEAPON);
		State qf = w.FindState('QuickFire');
		if (!psp || !qf || !psp.CurState)
			return;
		// only from Ready or from inside the gun's own shot (not while it is raised, lowered or reloading elsewhere)
		if (!w.InStateSequence(psp.CurState, w.FindState('Ready')) && !w.InStateSequence(psp.CurState, w.FindState('Fire')) && !w.InStateSequence(psp.CurState, qf))
			return;
		if (!w.CheckAmmo(Weapon.PrimaryFire, false))
			return;
		quickLast[hand] = level.maptime;
		player.refire = 0;
		w.bAltFire = false;
		player.SetPSprite(hand ? PSP_OFFHANDWEAPON : PSP_WEAPON, qf);
	}
}
