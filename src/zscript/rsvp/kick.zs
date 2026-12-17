// THE QUICK KICK (Vanilla+ only; Vanilla stays Doom, which has no kick). The zoom button kicks, any time, whatever the
// hands are doing: BD's quick kick as the other sets have it (WoS_Reloaded's RSQWS_Kicking), with Vanilla+'s own butt
// strike's numbers (2 x 5-15, berserk x10: rsvp/compat.gen.zs RSVP_ButtStrike). In VR a player's LineAttack runs from the
// gun hand down the gun (WoS's 2026-12-12 code read), so the leg's blow is a short invisible projectile from the body
// along the body's facing: 96 units (112 in the air) in LIFE tics. rsvp_kick turns it off. Run from
// RSVP_PlayerVanilla.PlayerThink.
class RSVP_KickBlow : Actor
{
	const LIFE = 3;
	int age;
	Default
	{
		Projectile;
		Radius 8;
		Height 16;
		Speed 32;
		DamageFunction (2 * random(5, 15));
		DamageType "Melee";
		+NOGRAVITY
		+BLOODSPLATTER
		+NOEXTREMEDEATH
		RenderStyle "None";
		Obituary "%o was kicked to death by %k.";
	}
	override void Tick()
	{
		Super.Tick();
		if (!bDestroyed && InStateSequence(CurState, SpawnState) && ++age >= LIFE)
			Destroy();	// reached nothing: a miss (the swing was already heard)
	}
	States
	{
	Spawn:
		TNT1 A 1;
		Loop;
	XDeath:
		TNT1 A 0 A_StartSound("rsvp/kickhit", CHAN_AUTO);
		Stop;
	Death:
	Crash:
		TNT1 A 0 A_StartSound("rsvp/kickwall", CHAN_AUTO, CHANF_DEFAULT, 0.6);
		Stop;
	}
}
class RSVP_KickBlowBerserk : RSVP_KickBlow { Default { DamageFunction (20 * random(5, 15)); } }

// the kick's timing, per player: the swing is heard at once, the blow lands WIND tics later; one kick every COOL tics
struct RSVP_KickState
{
	const WIND = 3;
	const COOL = 20;
}
